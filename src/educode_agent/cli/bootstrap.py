"""Shared project session bootstrap for chat/run commands."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from educode_agent.agents.supervisor import (
    MockSupervisorAgent,
    SupervisorAgent,
    build_supervisor_agent,
)
from educode_agent.config.loader import resolve_project_config
from educode_agent.config.paths import get_config_path, get_educode_dir
from educode_agent.config.project_config import (
    ProjectConfig,
    load_project_config,
    save_project_config,
)
from educode_agent.mcp import McpManager
from educode_agent.memory import SessionContext, SessionManager
from educode_agent.rag import CodeRetriever, create_embedder, create_qdrant_client
from educode_agent.skills import SkillManager
from educode_agent.tools import ExecutionContext, ToolRegistry, register_default_tools
from educode_agent.tools.approval import ApprovalDecision, register_approval_tool, show_git_diff

__all__ = [
    "ProjectSession",
    "ensure_project_initialized",
    "is_project_initialized",
    "open_project_session",
]


@dataclass
class ProjectSession:
    """Runtime handles for an interactive or single-shot agent session."""

    repo_root: Path
    config: ProjectConfig
    model: str
    session_manager: SessionManager
    session: SessionContext
    registry: ToolRegistry
    supervisor: SupervisorAgent | MockSupervisorAgent
    retriever: CodeRetriever | None

    def invoke(self, message: str) -> str:
        return self.supervisor.invoke(message)

    def close(self) -> None:
        self.session_manager.close()


def is_project_initialized(repo_root: Path | str) -> bool:
    return get_config_path(repo_root, create=False).exists()


def ensure_project_initialized(
    repo_root: Path | str,
    *,
    strict_api_keys: bool = True,
    index_repo: bool = True,
    mock_index: bool = False,
    progress_callback: Callable[[int, int, str], None] | None = None,
) -> ProjectConfig:
    """Initialize `.educode/` when missing and optionally index the repository."""
    root = Path(repo_root).resolve()
    get_educode_dir(root, create=True)

    if not is_project_initialized(root):
        config = ProjectConfig()
        save_project_config(root, config)
        _suggest_gitignore_entry(root)

    config = load_project_config(root, create_dirs=True)

    if strict_api_keys and not mock_index:
        from educode_agent.config.settings import load_settings

        load_settings(strict_api_keys=True)

    if index_repo:
        from educode_agent.rag import RepositoryIndexer

        qdrant_path = config.qdrant_path
        client = create_qdrant_client(path=qdrant_path, memory=mock_index)
        embedder = create_embedder(mock=mock_index)
        indexer = RepositoryIndexer(repo_root=root, client=client, embedder=embedder)
        indexer.index_repository(progress_callback=progress_callback)

    return config


def open_project_session(
    *,
    repo_root: Path | str,
    model: str,
    educode_home: Path | None = None,
    thread_id: str | None = None,
    auto_approve: bool | None = None,
    approve_callback: Callable[[str], bool] | None = None,
    debug: bool = False,
) -> ProjectSession:
    """Open a persistent supervisor session for chat or run commands."""
    root = Path(repo_root).resolve()
    resolved = resolve_project_config(root, educode_home=educode_home)
    selected_model = model
    effective_auto_approve = resolved.auto_approve if auto_approve is None else auto_approve

    session_manager = SessionManager(root)
    session = session_manager.load_or_create(thread_id)
    checkpointer = session_manager.get_checkpointer(session)

    registry = ToolRegistry()
    register_default_tools(registry)

    qdrant_path = resolved.qdrant_path
    mock_mode = selected_model.startswith("mock:")
    client = create_qdrant_client(path=qdrant_path, memory=mock_mode)
    embedder = create_embedder(mock=mock_mode)
    retriever = CodeRetriever(client=client, embedder=embedder)
    _register_search_tool(registry, retriever)

    mcp_manager = McpManager(root)
    mcp_manager.bootstrap()
    mcp_manager.register_tools(registry)

    skill = SkillManager.with_defaults().resolve(resolved.active_skill)

    def _approval_handler(prompt: str) -> ApprovalDecision:
        if approve_callback is not None:
            return "approved" if approve_callback(prompt) else "rejected"
        return "rejected"

    register_approval_tool(
        registry,
        handler=_approval_handler,
        auto_approve=effective_auto_approve,
    )

    execution_context = ExecutionContext(
        session_id=session.thread_id,
        repo_root=root,
        auto_approve=effective_auto_approve,
        approve_callback=_build_approve_callback(
            approve_callback,
            repo_root=root,
            auto_approve=effective_auto_approve,
        ),
    )

    supervisor = build_supervisor_agent(
        model=selected_model,
        registry=registry,
        execution_context=execution_context,
        checkpointer=checkpointer,
        thread_id=session.thread_id,
        skill_prompt=skill.system_prompt,
        debug=debug,
    )

    return ProjectSession(
        repo_root=root,
        config=resolved,
        model=selected_model,
        session_manager=session_manager,
        session=session,
        registry=registry,
        supervisor=supervisor,
        retriever=retriever,
    )


def _register_search_tool(registry: ToolRegistry, retriever: CodeRetriever) -> None:
    from educode_agent.tools.registry import ToolDefinition

    def _search(args: dict[str, Any], _ctx: ExecutionContext) -> dict[str, Any]:
        query = str(args.get("query", "")).strip()
        if not query:
            return {"error": "query is required"}
        hits = retriever.search(query)
        return {
            "results": [
                {
                    "file_path": hit.file_path,
                    "symbol": hit.symbol,
                    "score": hit.score,
                    "start_line": hit.start_line,
                    "end_line": hit.end_line,
                    "content": hit.content[:2000],
                }
                for hit in hits[:5]
            ]
        }

    registry.register(
        ToolDefinition(
            name="search_codebase",
            description="Semantic search over indexed repository source code.",
            handler=_search,
        )
    )


def _build_approve_callback(
    callback: Callable[[str], bool] | None,
    *,
    repo_root: Path,
    auto_approve: bool,
) -> Callable[[str], bool] | None:
    if auto_approve:
        return None

    def _callback(prompt: str) -> bool:
        if "diff" in prompt.lower() and callback is not None:
            diff = show_git_diff(str(repo_root))
            callback(f"{prompt}\n\n{diff}")
        if callback is None:
            return False
        return callback(prompt)

    return _callback


def _suggest_gitignore_entry(repo_root: Path) -> None:
    gitignore = repo_root / ".gitignore"
    entry = ".educode/"
    if gitignore.exists():
        content = gitignore.read_text(encoding="utf-8")
        if entry.strip("/") in content:
            return
        gitignore.write_text(content.rstrip() + f"\n{entry}\n", encoding="utf-8")
        return
    gitignore.write_text(f"{entry}\n", encoding="utf-8")
