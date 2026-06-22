# EduCode Agent — Implementation Backlog

> **Product:** Autonomous coding agent (Claude Code–style), local-first, RAG-aware, multi-agent supervisor pattern.  
> **Package:** `educode-agent` · CLI: `educode` · Source: `src/educode_agent/`  
> **Source of truth:** `CodingAgent_Architecture.html`  
> **Stack policy:** Poetry · LangChain **v1.x** agents API · **no LangGraph as application code**

---

## Technical standards (read before CA-001)

### Poetry — project management

| Task | Command |
|------|---------|
| Install project | `poetry install` |
| Install with dev tools | `poetry install --with dev` |
| Add runtime dep | `poetry add <package>` |
| Add dev dep | `poetry add --group dev <package>` |
| Run CLI / tests | `poetry run educode …` · `poetry run pytest …` |
| Run linter | `poetry run ruff check src/ tests/` |
| Build for release | `poetry build` |
| Publish (release story) | `poetry publish` |

- Use **Poetry** (`pyproject.toml` + `poetry.lock`) — not `pip install -e .`, not setuptools `[project]` layout.
- Commit **`poetry.lock`** after dependency stories (CA-002, CA-003).
- CI uses `poetry install --with dev` and `poetry run …` for all commands.
- Entry point: `[tool.poetry.scripts]` → `educode = "educode_agent.main:app"`.

### LangChain v1 — agents API (required)

Use the **LangChain 1.x** surface documented at [docs.langchain.com](https://docs.langchain.com/oss/python/langchain/agents). Pin `langchain>=1.0,<2`.

**Required patterns:**

```python
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.embeddings import init_embeddings
from langchain.tools import tool

model = init_chat_model("openai:gpt-4o")  # or skill override string
agent = create_agent(
    model=model,
    tools=[...],
    system_prompt="...",
    checkpointer=...,       # optional; required for resume
    middleware=[...],       # optional; HITL, summarization
    response_format=...,    # optional; structured planner output
)
result = agent.invoke(
    {"messages": [{"role": "user", "content": "..."}]},
    config={"configurable": {"thread_id": "sess_abc"}},
)
# result["messages"] — full history; result.get("structured_response") when response_format set
```

**Streaming (not deprecated `stream_mode` on old executors):**

```python
for event in agent.stream_events({"messages": [...]}, config=config):
    ...  # see LangChain Streaming docs
```

**Persistence:** pass `checkpointer=` to `create_agent`. For local SQLite use `SqliteSaver` from **`langgraph-checkpoint-sqlite`** (official checkpointer package). Pass `thread_id` via `config={"configurable": {"thread_id": ...}}`. Do **not** hand-roll message serialization when the checkpointer API suffices.

**HITL:** prefer `HumanInTheLoopMiddleware` from `langchain.agents.middleware` on agents that call destructive tools; keep supervisor `approval_tool` for explicit UX per architecture.

**Summarization:** prefer `SummarizationMiddleware` from `langchain.agents.middleware` over custom compressors where applicable.

### Do NOT use (deprecated or wrong layer)

| Avoid | Use instead |
|-------|-------------|
| `AgentExecutor`, `initialize_agent`, `create_react_agent` | `langchain.agents.create_agent` |
| `langchain-classic` | `langchain` v1.x |
| `agent.run("...")` | `agent.invoke({"messages": [...]}, config=...)` |
| `ChatOpenAI(...)` directly in agent code | `init_chat_model("openai:...")` |
| `OpenAIEmbeddings(...)` directly | `init_embeddings("openai:text-embedding-3-small")` |
| `model.with_structured_output(Schema)` for planner | `create_agent(..., response_format=Schema)` |
| Custom `StateGraph` / `langgraph.prebuilt.*` | `create_agent` only — **no LangGraph application code** |
| `langgraph` package for building graphs | Not in this project; checkpoint saver subpackage only |
| `ConversationBufferMemory`, `LLMChain` | `checkpointer` + `thread_id` on `create_agent` |
| `@tool` from ad-hoc modules without LangChain | `from langchain.tools import tool` |

> **LangGraph clarification:** `create_agent` may use LangGraph internally at runtime — that is fine. This project must **not** import `langgraph.graph`, build custom graphs, or use `langgraph.prebuilt.create_react_agent`. All agent behavior is composed via **`create_agent`**, **middleware**, and **tools**.

---

## How to use this backlog

1. **Work top-to-bottom within each epic** unless a story explicitly lists dependencies elsewhere.
2. **One story = one git commit.** Do not batch unrelated changes.
3. **Definition of done (every story):**
   - Code is typed (mypy-clean for touched modules)
   - Unit tests cover the new behavior (no network in unit tests)
   - `poetry run ruff check` and `poetry run ruff format` pass
   - Only LangChain v1 APIs (see table above); no deprecated symbols
   - Story acceptance criteria are met
4. **Suggested commit format:** `feat(<scope>): <short description> (CA-XXX)`
5. **Status values:** `backlog` → `in_progress` → `done` (update as you go)

### Story size guide

| Size | Meaning | Typical scope |
|------|---------|---------------|
| **XS** | ≤2 hours | Single file, models, thin wrapper |
| **S** | 2–4 hours | One module + tests |
| **M** | 4–8 hours | Module + integration touchpoint |

---

## Epic map (build order)

| # | Epic | Stories | Outcome |
|---|------|---------|---------|
| E00 | Project foundation | CA-001 – CA-008 | Poetry project + installable empty package + dev tooling |
| E01 | Configuration | CA-009 – CA-014 | Settings, `.educode/` layout, env validation |
| E02 | CLI shell | CA-015 – CA-022 | Click app, commands stubbed, Rich theme |
| E03 | Tool registry & file ops | CA-023 – CA-032 | Built-in read/write tools, staging |
| E04 | Security & sandbox | CA-033 – CA-040 | Sandbox, HITL, rate limits, audit log |
| E05 | Memory & sessions | CA-041 – CA-048 | `create_agent` checkpointer, thread_id, session manager |
| E06 | RAG pipeline | CA-049 – CA-062 | Chunk, embed, index, retrieve, cache |
| E07 | Skills layer | CA-063 – CA-072 | YAML skills, SkillManager, built-in catalogue |
| E08 | MCP integration | CA-073 – CA-082 | MCP client, manager, CLI |
| E09 | Agent orchestration | CA-083 – CA-098 | `create_agent` supervisor + sub-agent tools |
| E10 | Terminal UI | CA-099 – CA-108 | Panels, progress, chat TUI, streaming |
| E11 | Observability | CA-109 – CA-116 | Tracing, cost tracking, metrics, eval |
| E12 | Long-running projects | CA-117 – CA-130 | Manifest, StoryExecutor, plan/resume |
| E13 | Init & distribution | CA-131 – CA-140 | `educode init`, hooks, CI/CD, PyPI |
| E14 | Integration & hardening | CA-141 – CA-150 | End-to-end flows, evals, docs |

**Total: 150 byte-sized stories** — each intended as a single, reviewable commit.

---

## E00 — Project foundation

### CA-001 — Initialize repository with Poetry + src layout
- **Size:** XS | **Priority:** P0 | **Depends on:** —
- **Description:** Create `educode-agent` repo with Poetry (`pyproject.toml`), `package-mode = false` or `src` layout via `[tool.poetry.packages]`, `src/educode_agent/` skeleton, empty `tests/`, `.gitignore` (`.venv`, `.educode/`, `dist/`, `__pycache__`).
- **Acceptance criteria:**
  - `poetry install` succeeds (minimal metadata only)
  - Package imports as `educode_agent`
  - `python = "^3.11"` in `[tool.poetry.dependencies]`
- **Files:** `pyproject.toml`, `src/educode_agent/__init__.py`, `.gitignore`
- **Commit:** `feat(core): initialize poetry src-layout skeleton (CA-001)`

---

### CA-002 — Pin core runtime dependencies via Poetry
- **Size:** XS | **Priority:** P0 | **Depends on:** CA-001
- **Description:** `poetry add` production deps per architecture §6. **Required:** `langchain` (^1.0), `langchain-openai`, `langchain-qdrant`, `langgraph-checkpoint-sqlite` (SqliteSaver for `create_agent` checkpointer only), `mcp`, `pyyaml`, `qdrant-client`, `click`, `rich`, `textual`, `pydantic`, `pydantic-settings`, `gitpython`, `tavily-python`, `langsmith`, `redis`, `tree-sitter`, `tree-sitter-python`, `sentence-transformers`. **Do not add** `langgraph` (graph building) or `langchain-classic`.
- **Acceptance criteria:**
  - `poetry install` resolves cleanly
  - `poetry run python -c "from langchain.agents import create_agent"` works
- **Files:** `pyproject.toml`, `poetry.lock`
- **Commit:** `feat(deps): add core runtime dependencies via poetry (CA-002)`

---

### CA-003 — Add dev dependency group and tooling configuration
- **Size:** S | **Priority:** P0 | **Depends on:** CA-002
- **Description:** `poetry add --group dev pytest pytest-asyncio pytest-cov pytest-vcr ruff mypy`. Configure `[tool.ruff]`, `[tool.mypy]`, `[tool.pytest.ini_options]` in `pyproject.toml`. Commit `poetry.lock`.
- **Acceptance criteria:**
  - `poetry install --with dev` works
  - `poetry run ruff check src/` runs (empty pass)
- **Files:** `pyproject.toml`, `poetry.lock`
- **Commit:** `feat(dev): add poetry dev group and tool config (CA-003)`

---

### CA-004 — Wire CLI entry point stub
- **Size:** XS | **Priority:** P0 | **Depends on:** CA-001
- **Description:** Add `[tool.poetry.scripts] educode = "educode_agent.main:app"`. Implement `main.py` with empty Click group printing version.
- **Acceptance criteria:**
  - `poetry run educode --version` prints package version
  - `poetry run educode --help` lists top-level group
- **Files:** `src/educode_agent/main.py`, `src/educode_agent/__init__.py` (version), `pyproject.toml`
- **Commit:** `feat(cli): add educode entry point stub (CA-004)`

---

### CA-005 — Create package directory scaffold (empty modules)
- **Size:** S | **Priority:** P0 | **Depends on:** CA-004
- **Description:** Create folder tree from architecture §5 with `__init__.py` in each package. No implementation yet.
- **Acceptance criteria:**
  - All packages importable: `cli`, `agents`, `tools`, `rag`, `memory`, `skills`, `mcp`, `security`, `observability`, `config`, `tasks`
- **Files:** `src/educode_agent/**/__init__.py`
- **Commit:** `feat(core): scaffold package directory structure (CA-005)`

---

### CA-006 — Add `.env.example` and document required env vars
- **Size:** XS | **Priority:** P1 | **Depends on:** CA-001
- **Description:** Document `OPENAI_API_KEY`, `LANGCHAIN_API_KEY`, `QDRANT_URL` (optional), `TAVILY_API_KEY` (optional).
- **Acceptance criteria:**
  - `.env.example` committed; `.env` in `.gitignore`
- **Files:** `.env.example`, `.gitignore`
- **Commit:** `docs(config): add env example file (CA-006)`

---

### CA-007 — Add GitHub Actions CI skeleton (Poetry + lint)
- **Size:** S | **Priority:** P1 | **Depends on:** CA-003
- **Description:** `.github/workflows/ci.yml`: checkout, Python 3.11/3.12 matrix, install Poetry (`snok/install-poetry@v1`), `poetry install --with dev`, `poetry run ruff check` + `ruff format --check`.
- **Acceptance criteria:**
  - Workflow runs on push/PR
- **Files:** `.github/workflows/ci.yml`
- **Commit:** `ci: add poetry ruff lint workflow (CA-007)`

---

### CA-008 — Add pytest smoke test and CI test job
- **Size:** XS | **Priority:** P1 | **Depends on:** CA-007
- **Description:** `tests/unit/test_version.py` asserts version string. Extend CI with `poetry run pytest tests/unit/`.
- **Acceptance criteria:**
  - CI runs unit tests green
- **Files:** `tests/unit/test_version.py`, `.github/workflows/ci.yml`
- **Commit:** `test(core): add version smoke test and CI test job (CA-008)`

---

## E01 — Configuration

### CA-009 — Implement `defaults.py` with canonical defaults
- **Size:** S | **Priority:** P0 | **Depends on:** CA-005
- **Description:** Default model (`gpt-4o`), token budgets, HNSW params, sandbox timeout, rate-limit defaults.
- **Acceptance criteria:**
  - Typed constants/dataclass exported from `config/defaults.py`
  - Unit test asserts key defaults match architecture doc
- **Files:** `src/educode_agent/config/defaults.py`, `tests/unit/test_defaults.py`
- **Commit:** `feat(config): add application defaults (CA-009)`

---

### CA-010 — Implement Pydantic `Settings` from env
- **Size:** S | **Priority:** P0 | **Depends on:** CA-009
- **Description:** `config/settings.py` using `pydantic-settings`: API keys, model overrides, paths, feature flags.
- **Acceptance criteria:**
  - Settings load from env vars
  - Missing `OPENAI_API_KEY` raises clear validation error when strict mode enabled
- **Files:** `src/educode_agent/config/settings.py`, `tests/unit/test_settings.py`
- **Commit:** `feat(config): add pydantic settings loader (CA-010)`

---

### CA-011 — Implement `.educode/` path resolver
- **Size:** S | **Priority:** P0 | **Depends on:** CA-010
- **Description:** Utility to resolve project `.educode/` dir, ensure subdirs: `tasks/`, paths for `config.yaml`, `sessions.db`, `audit.log`.
- **Acceptance criteria:**
  - `get_educode_dir(repo_root)` creates dir on demand (configurable)
  - Unit test uses tmp_path
- **Files:** `src/educode_agent/config/paths.py`, `tests/unit/test_paths.py`
- **Commit:** `feat(config): add educode directory path resolver (CA-011)`

---

### CA-012 — Implement per-project `config.yaml` load/save
- **Size:** S | **Priority:** P0 | **Depends on:** CA-011
- **Description:** Read/write `.educode/config.yaml`: active_skill, model, token_budget, qdrant_path, feature toggles.
- **Acceptance criteria:**
  - Round-trip save/load preserves all fields
  - Invalid YAML raises typed error
- **Files:** `src/educode_agent/config/project_config.py`, `tests/unit/test_project_config.py`
- **Commit:** `feat(config): add per-project config.yaml persistence (CA-012)`

---

### CA-013 — Merge global `~/.educode/` and project config
- **Size:** S | **Priority:** P1 | **Depends on:** CA-012
- **Description:** Layered config: defaults → user home `~/.educode/config.yaml` → project `.educode/config.yaml`.
- **Acceptance criteria:**
  - Project overrides user; user overrides defaults
  - Test covers precedence
- **Files:** `src/educode_agent/config/loader.py`, `tests/unit/test_config_loader.py`
- **Commit:** `feat(config): add layered config resolution (CA-013)`

---

### CA-014 — Add `educode config` commands (show/set)
- **Size:** S | **Priority:** P1 | **Depends on:** CA-013, CA-015
- **Description:** `educode config show`, `educode config set key=value`.
- **Acceptance criteria:**
  - CLI writes to project config.yaml
  - Rich table output for `show`
- **Files:** `src/educode_agent/cli/commands/config.py`, `tests/unit/test_config_cli.py`
- **Commit:** `feat(cli): add config show and set commands (CA-014)`

---

## E02 — CLI shell

### CA-015 — Implement Click app with global options
- **Size:** S | **Priority:** P0 | **Depends on:** CA-004, CA-010
- **Description:** `cli/app.py`: `--verbose`, `--model`, `--repo` (default cwd). Wire subcommand groups.
- **Acceptance criteria:**
  - Global options propagate to context object
- **Files:** `src/educode_agent/cli/app.py`, `tests/unit/test_cli_app.py`
- **Commit:** `feat(cli): add click app with global options (CA-015)`

---

### CA-016 — Implement Rich theme module
- **Size:** S | **Priority:** P1 | **Depends on:** CA-015
- **Description:** `cli/ui/theme.py` with named styles: agent, success, warning, error, muted (per architecture §7).
- **Acceptance criteria:**
  - `THEME` export used by at least one panel test
- **Files:** `src/educode_agent/cli/ui/theme.py`
- **Commit:** `feat(ui): add rich theme styles (CA-016)`

---

### CA-017 — Stub CLI commands: init, chat, run, status
- **Size:** S | **Priority:** P0 | **Depends on:** CA-015
- **Description:** Register command modules; each prints "not implemented" with exit code 0 for now.
- **Acceptance criteria:**
  - `educode init`, `chat`, `run`, `status` appear in `--help`
- **Files:** `src/educode_agent/cli/commands/{init,chat,run,status}.py`
- **Commit:** `feat(cli): stub init chat run status commands (CA-017)`

---

### CA-018 — Add structured logging setup
- **Size:** S | **Priority:** P1 | **Depends on:** CA-015
- **Description:** `logging` config driven by `--verbose`; quiet by default, DEBUG when verbose.
- **Acceptance criteria:**
  - Log output respects verbosity
- **Files:** `src/educode_agent/cli/logging_setup.py`, `tests/unit/test_logging_setup.py`
- **Commit:** `feat(cli): add verbosity-controlled logging (CA-018)`

---

### CA-019 — Implement `agent_header_panel()` UI component
- **Size:** S | **Priority:** P1 | **Depends on:** CA-016
- **Description:** `cli/ui/panels.py`: version, thread_id, model, budget display.
- **Acceptance criteria:**
  - Snapshot or string assertion on panel render
- **Files:** `src/educode_agent/cli/ui/panels.py`, `tests/unit/test_panels.py`
- **Commit:** `feat(ui): add agent header panel (CA-019)`

---

### CA-020 — Implement error and completion panels
- **Size:** S | **Priority:** P1 | **Depends on:** CA-019
- **Description:** `error_panel(exc)`, `completion_panel(stats)` with tokens, cost, duration placeholders.
- **Acceptance criteria:**
  - Panels render without exception for sample data
- **Files:** `src/educode_agent/cli/ui/panels.py`
- **Commit:** `feat(ui): add error and completion panels (CA-020)`

---

### CA-021 — Add `educode skill` and `educode mcp` command groups (stubs)
- **Size:** XS | **Priority:** P2 | **Depends on:** CA-017
- **Description:** Register empty subgroups for future stories.
- **Acceptance criteria:**
  - Groups visible in help
- **Files:** `src/educode_agent/cli/commands/skill.py`, `mcp.py`
- **Commit:** `feat(cli): stub skill and mcp command groups (CA-021)`

---

### CA-022 — Add `educode plan` and `educode story` command stubs
- **Size:** XS | **Priority:** P2 | **Depends on:** CA-017
- **Description:** Stub long-running task commands per architecture §11.
- **Acceptance criteria:**
  - Commands registered in CLI help
- **Files:** `src/educode_agent/cli/commands/plan.py`, `story.py`
- **Commit:** `feat(cli): stub plan and story commands (CA-022)`

---

## E03 — Tool registry & file ops

### CA-023 — Implement `ToolRegistry` core (register/list/filter)
- **Size:** S | **Priority:** P0 | **Depends on:** CA-005
- **Description:** `tools/registry.py`: register, deregister, `for_agent(role)`, `all()`, metadata (source, allowlist).
- **Acceptance criteria:**
  - Unit tests for register + role filter
  - Thread-safe or documented single-thread use
- **Files:** `src/educode_agent/tools/registry.py`, `tests/unit/test_tool_registry.py`
- **Commit:** `feat(tools): add tool registry with role filtering (CA-023)`

---

### CA-024 — Implement `read_file` tool
- **Size:** S | **Priority:** P0 | **Depends on:** CA-023
- **Description:** LangChain `tool` (`from langchain.tools import tool`) reading file with path validation (must be under repo root).
- **Acceptance criteria:**
  - Rejects path traversal (`../etc/passwd`)
  - Returns content or clear error
- **Files:** `src/educode_agent/tools/file_ops.py`, `tests/unit/test_file_ops.py`
- **Commit:** `feat(tools): add read_file tool with path validation (CA-024)`

---

### CA-025 — Implement `list_dir` tool
- **Size:** XS | **Priority:** P0 | **Depends on:** CA-024
- **Description:** List directory entries with optional glob; repo-root scoped.
- **Acceptance criteria:**
  - Unit test on tmp repo structure
- **Files:** `src/educode_agent/tools/file_ops.py`
- **Commit:** `feat(tools): add list_dir tool (CA-025)`

---

### CA-026 — Implement staged write buffer (`write_file_staged`)
- **Size:** M | **Priority:** P0 | **Depends on:** CA-024
- **Description:** In-memory staging area per session: stage writes, don't touch disk until `commit_staged`.
- **Acceptance criteria:**
  - Staged changes retrievable as unified diff
  - No filesystem writes before commit
- **Files:** `src/educode_agent/tools/file_ops.py`, `tests/unit/test_staged_writes.py`
- **Commit:** `feat(tools): add staged write buffer for HITL (CA-026)`

---

### CA-027 — Implement `commit_staged` and real `write_file`
- **Size:** S | **Priority:** P0 | **Depends on:** CA-026
- **Description:** Commit staged files atomically; create parent dirs; record files changed.
- **Acceptance criteria:**
  - Atomic write via temp file + rename
  - Returns list of committed paths
- **Files:** `src/educode_agent/tools/file_ops.py`
- **Commit:** `feat(tools): add commit_staged and atomic write (CA-027)`

---

### CA-028 — Implement `diff_panel` / `show_staged_diff` helper
- **Size:** S | **Priority:** P1 | **Depends on:** CA-026, CA-019
- **Description:** Generate unified diff from staged buffer; Rich syntax-highlighted display.
- **Acceptance criteria:**
  - Diff shows additions/deletions correctly
- **Files:** `src/educode_agent/cli/ui/panels.py`, `src/educode_agent/tools/file_ops.py`
- **Commit:** `feat(ui): add staged diff display (CA-028)`

---

### CA-029 — Register built-in file tools in registry
- **Size:** XS | **Priority:** P0 | **Depends on:** CA-023, CA-027
- **Description:** Auto-register read/list/stage/commit on startup with correct agent allowlists.
- **Acceptance criteria:**
  - `ToolRegistry.for_agent("coder")` includes write tools; `reviewer` does not
- **Files:** `src/educode_agent/tools/builtin.py`, `tests/unit/test_builtin_registration.py`
- **Commit:** `feat(tools): register built-in file tools (CA-029)`

---

### CA-030 — Implement `git_diff` and `git_log` via GitPython
- **Size:** S | **Priority:** P1 | **Depends on:** CA-023
- **Description:** `tools/git_ops.py`: read-only git operations.
- **Acceptance criteria:**
  - Works against tmp git repo in tests
- **Files:** `src/educode_agent/tools/git_ops.py`, `tests/unit/test_git_ops.py`
- **Commit:** `feat(tools): add git_diff and git_log tools (CA-030)`

---

### CA-031 — Implement `git_commit` and `git_branch` (gated)
- **Size:** S | **Priority:** P2 | **Depends on:** CA-030
- **Description:** Mutating git ops marked for approval gate; disabled without explicit config.
- **Acceptance criteria:**
  - Requires `allow_git_write=true` in config
- **Files:** `src/educode_agent/tools/git_ops.py`
- **Commit:** `feat(tools): add gated git_commit and git_branch (CA-031)`

---

### CA-032 — Implement `code_analysis` helpers (AST parse, find function)
- **Size:** S | **Priority:** P2 | **Depends on:** CA-023
- **Description:** `tools/code_analysis.py`: `ast_parse`, `find_function`, `get_imports`.
- **Acceptance criteria:**
  - Parses Python file and locates function by name
- **Files:** `src/educode_agent/tools/code_analysis.py`, `tests/unit/test_code_analysis.py`
- **Commit:** `feat(tools): add AST code analysis helpers (CA-032)`

---

## E04 — Security & sandbox

### CA-033 — Implement subprocess sandbox wrapper
- **Size:** S | **Priority:** P0 | **Depends on:** CA-009
- **Description:** `security/sandbox.py`: isolated env, cwd restriction, timeout, output capture.
- **Acceptance criteria:**
  - Kills process on timeout
  - Cannot write outside sandbox cwd
- **Files:** `src/educode_agent/security/sandbox.py`, `tests/unit/test_sandbox.py`
- **Commit:** `feat(security): add subprocess sandbox wrapper (CA-033)`

---

### CA-034 — Implement `run_terminal` tool (sandboxed)
- **Size:** S | **Priority:** P0 | **Depends on:** CA-033, CA-023
- **Description:** `tools/terminal.py`: run shell command through sandbox; allowlist runner/fixer roles.
- **Acceptance criteria:**
  - Returns stdout/stderr/exit code as structured string
- **Files:** `src/educode_agent/tools/terminal.py`, `tests/unit/test_terminal_tool.py`
- **Commit:** `feat(tools): add sandboxed run_terminal tool (CA-034)`

---

### CA-035 — Implement `PermissionModel` (role → tools map)
- **Size:** S | **Priority:** P0 | **Depends on:** CA-023
- **Description:** `security/permissions.py`: canonical allowlists per agent role per architecture §3.
- **Acceptance criteria:**
  - Matches architecture table (planner read-only, etc.)
- **Files:** `src/educode_agent/security/permissions.py`, `tests/unit/test_permissions.py`
- **Commit:** `feat(security): add agent role permission model (CA-035)`

---

### CA-036 — Implement session rate limiter (token bucket)
- **Size:** S | **Priority:** P1 | **Depends on:** CA-009
- **Description:** `security/rate_limiter.py`: max 10 tool calls/min/session (configurable).
- **Acceptance criteria:**
  - Raises `RateLimitExceeded` when breached
  - Unit test with fake clock
- **Files:** `src/educode_agent/security/rate_limiter.py`, `tests/unit/test_rate_limiter.py`
- **Commit:** `feat(security): add per-session tool call rate limiter (CA-036)`

---

### CA-037 — Implement audit log writer
- **Size:** S | **Priority:** P1 | **Depends on:** CA-011
- **Description:** Append-only `.educode/audit.log` JSON lines: timestamp, agent, tool, args hash, duration, result status.
- **Acceptance criteria:**
  - Each tool call produces one audit entry
  - Secrets redacted from args
- **Files:** `src/educode_agent/security/audit.py`, `tests/unit/test_audit.py`
- **Commit:** `feat(security): add tool call audit log (CA-037)`

---

### CA-038 — Implement `approval_tool` + `HumanInTheLoopMiddleware` hooks
- **Size:** M | **Priority:** P0 | **Depends on:** CA-028
- **Description:** `tools/approval.py`: supervisor-facing `approval_tool` (prompt y/n/diff; support `--auto-approve`). For coder/runner agents, also register `HumanInTheLoopMiddleware(interrupt_on={...})` via `build_agent` when wired in CA-083. Persist state via checkpointer before blocking.
- **Acceptance criteria:**
  - Returns "approved" / "rejected"
  - Diff option shows staged diff
- **Files:** `src/educode_agent/tools/approval.py`, `tests/unit/test_approval_tool.py`
- **Commit:** `feat(tools): add HITL approval tool and middleware hooks (CA-038)`

---

### CA-039 — Implement prompt injection scanner (baseline)
- **Size:** M | **Priority:** P1 | **Depends on:** CA-005
- **Description:** `security/input_validator.py`: heuristic scan on external content before LLM injection; flag/sanitize suspicious patterns.
- **Acceptance criteria:**
  - Detects common injection phrases in tests
  - Configurable strict mode blocks vs warns
- **Files:** `src/educode_agent/security/input_validator.py`, `tests/unit/test_input_validator.py`
- **Commit:** `feat(security): add prompt injection scanner (CA-039)`

---

### CA-040 — Wire security checks into tool execution middleware
- **Size:** S | **Priority:** P1 | **Depends on:** CA-036, CA-037, CA-035
- **Description:** Central tool executor: permissions → rate limit → audit → run.
- **Acceptance criteria:**
  - Disallowed tool raises before execution
  - Audit log written on success and failure
- **Files:** `src/educode_agent/tools/executor.py`, `tests/unit/test_tool_executor.py`
- **Commit:** `feat(tools): add security middleware for tool execution (CA-040)`

---

## E05 — Memory & sessions

> Agent conversation state is owned by **`create_agent(..., checkpointer=...)`** + `thread_id` in invoke config — not custom `ConversationBufferMemory` or hand-rolled message tables.

### CA-041 — Implement `SqliteSaver` checkpointer factory
- **Size:** S | **Priority:** P0 | **Depends on:** CA-011
- **Description:** `memory/checkpointer.py`: factory returning `SqliteSaver.from_conn_string(".educode/sessions.db")` via `from langgraph.checkpoint.sqlite import SqliteSaver` (package: `langgraph-checkpoint-sqlite`). Call `.setup()` on first use. Tests use `:memory:` or tmp file.
- **Acceptance criteria:**
  - Checkpointer creates DB at configured path
  - No imports from `langgraph.graph` or `langgraph.prebuilt`
- **Files:** `src/educode_agent/memory/checkpointer.py`, `tests/unit/test_checkpointer.py`
- **Commit:** `feat(memory): add sqlite checkpointer factory for create_agent (CA-041)`

---

### CA-042 — Implement invoke `config` helper (`thread_id`, `checkpoint_id`)
- **Size:** S | **Priority:** P0 | **Depends on:** CA-041
- **Description:** `memory/config.py`: `build_agent_config(thread_id) -> {"configurable": {"thread_id": ...}}` per LangChain v1 persistence docs. Optional helpers to read last checkpoint state for resume UI.
- **Acceptance criteria:**
  - Same `thread_id` preserves history across two `agent.invoke` calls in test
- **Files:** `src/educode_agent/memory/config.py`, `tests/unit/test_agent_config.py`
- **Commit:** `feat(memory): add thread_id config helper for agent invoke (CA-042)`

---

### CA-043 — Smoke test: `create_agent` + checkpointer round-trip
- **Size:** S | **Priority:** P0 | **Depends on:** CA-042
- **Description:** Integration-style unit test: `init_chat_model` (mocked), `create_agent(..., checkpointer=SqliteSaver)`, two invokes with same `thread_id`, assert message history grows. Validates our persistence wiring before building sub-agents.
- **Acceptance criteria:**
  - Uses `agent.invoke({"messages": [...]}, config=...)` only — no `agent.run`
  - Second invoke sees prior turns in `result["messages"]`
- **Files:** `tests/unit/test_create_agent_persistence.py`
- **Commit:** `test(memory): verify create_agent checkpointer round-trip (CA-043)`

---

### CA-044 — Implement session `thread_id` generator
- **Size:** XS | **Priority:** P0 | **Depends on:** CA-011
- **Description:** `sha256(repo_path + timestamp)[:8]` per architecture §3.
- **Acceptance criteria:**
  - Deterministic length 8 hex chars
  - Collision-resistant enough for local use
- **Files:** `src/educode_agent/memory/session.py`, `tests/unit/test_session.py`
- **Commit:** `feat(memory): add thread_id generator (CA-044)`

---

### CA-045 — Implement `SessionManager` (create/load/budget metadata)
- **Size:** M | **Priority:** P0 | **Depends on:** CA-042, CA-044, CA-012
- **Description:** Create session, load existing, track metadata: start time, task, files modified, token counters. Expose `thread_id` and `build_agent_config()` for `create_agent` invocations. Resume = same `thread_id` + existing checkpointer state (no manual message reload).
- **Acceptance criteria:**
  - `session.cost_so_far()` callable (stub cost ok for now)
  - Resume reuses `thread_id` from session metadata
- **Files:** `src/educode_agent/memory/session.py`, `tests/unit/test_session_manager.py`
- **Commit:** `feat(memory): add session manager (CA-045)`

---

### CA-046 — Implement working memory budget tracker
- **Size:** S | **Priority:** P1 | **Depends on:** CA-045
- **Description:** `memory/working.py`: track context token estimate; trigger compression at 80%.
- **Acceptance criteria:**
  - `should_compress()` true at threshold
- **Files:** `src/educode_agent/memory/working.py`, `tests/unit/test_working_memory.py`
- **Commit:** `feat(memory): add working memory budget tracker (CA-046)`

---

### CA-047 — Add `SummarizationMiddleware` for long conversations
- **Size:** M | **Priority:** P1 | **Depends on:** CA-046, **CA-083** *(implement right after CA-083)*
- **Description:** Use `SummarizationMiddleware` from `langchain.agents.middleware` in `build_agent` when `should_compress()` is true — not a bespoke summarizer. Configure trigger threshold to match 80% working-memory budget.
- **Acceptance criteria:**
  - Middleware attached conditionally in `build_agent`
  - Unit test asserts middleware list includes summarization when over threshold
- **Files:** `src/educode_agent/agents/base.py`, `src/educode_agent/memory/working.py`, `tests/unit/test_summarization_middleware.py`
- **Commit:** `feat(agents): add summarization middleware for long context (CA-047)`

---

### CA-048 — Implement episodic memory store (SQLite)
- **Size:** S | **Priority:** P2 | **Depends on:** CA-011
- **Description:** `memory/episodic.py`: separate SQLite table for past session summaries (not agent checkpointer tables). Retrieve by keyword overlap (semantic later).
- **Acceptance criteria:**
  - Save and retrieve session by similarity query
- **Files:** `src/educode_agent/memory/episodic.py`, `tests/unit/test_episodic.py`
- **Commit:** `feat(memory): add episodic memory store (CA-048)`

---

## E06 — RAG pipeline

### CA-049 — Implement Qdrant local client factory
- **Size:** S | **Priority:** P0 | **Depends on:** CA-010
- **Description:** `rag/client.py`: `QdrantClient(path=~/.educode/qdrant)` or `:memory:` for tests.
- **Acceptance criteria:**
  - Factory returns working client in unit tests
- **Files:** `src/educode_agent/rag/client.py`, `tests/unit/test_qdrant_client.py`
- **Commit:** `feat(rag): add qdrant client factory (CA-049)`

---

### CA-050 — Implement Tree-sitter AST chunker (Python)
- **Size:** M | **Priority:** P0 | **Depends on:** CA-005
- **Description:** `rag/chunker.py`: chunk at function/class boundaries with metadata (file, symbol, lines).
- **Acceptance criteria:**
  - Chunks `.py` file into semantically coherent pieces
  - Skips binary files
- **Files:** `src/educode_agent/rag/chunker.py`, `tests/unit/test_chunker.py`
- **Commit:** `feat(rag): add tree-sitter python chunker (CA-050)`

---

### CA-051 — Implement embedder via `init_embeddings`
- **Size:** S | **Priority:** P0 | **Depends on:** CA-010
- **Description:** `rag/embedder.py`: wrap `init_embeddings("openai:text-embedding-3-small")` with batching for `embed_documents`. Mock in tests.
- **Acceptance criteria:**
  - Uses `from langchain.embeddings import init_embeddings` — not `OpenAIEmbeddings` directly
  - Batches requests up to N texts per call
- **Files:** `src/educode_agent/rag/embedder.py`, `tests/unit/test_embedder.py`
- **Commit:** `feat(rag): add init_embeddings embedder with batching (CA-051)`

---

### CA-052 — Implement Qdrant collection setup (HNSW params)
- **Size:** S | **Priority:** P0 | **Depends on:** CA-049
- **Description:** Create collection with HNSW config from defaults; payload schema for file path, symbol, hash.
- **Acceptance criteria:**
  - Idempotent create collection
- **Files:** `src/educode_agent/rag/collections.py`, `tests/unit/test_collections.py`
- **Commit:** `feat(rag): add qdrant collection setup (CA-052)`

---

### CA-053 — Implement RAG manifest (file hash tracking)
- **Size:** S | **Priority:** P0 | **Depends on:** CA-011
- **Description:** `rag/manifest.py`: `.educode/rag_manifest.json` maps file → content hash, chunk ids.
- **Acceptance criteria:**
  - Detects changed/new/deleted files
- **Files:** `src/educode_agent/rag/manifest.py`, `tests/unit/test_rag_manifest.py`
- **Commit:** `feat(rag): add rag manifest for incremental indexing (CA-053)`

---

### CA-054 — Implement single-file index upsert
- **Size:** S | **Priority:** P0 | **Depends on:** CA-050, CA-051, CA-052
- **Description:** Chunk → embed → upsert to Qdrant; update manifest entry.
- **Acceptance criteria:**
  - Re-index updates only changed chunks
- **Files:** `src/educode_agent/rag/indexer.py`, `tests/unit/test_indexer_single.py`
- **Commit:** `feat(rag): add single-file index upsert (CA-054)`

---

### CA-055 — Implement full-repo indexer orchestrator
- **Size:** M | **Priority:** P0 | **Depends on:** CA-054, CA-053
- **Description:** Walk repo respecting `.gitignore`; batch index; progress callback for UI.
- **Acceptance criteria:**
  - Indexes sample repo in tests
  - Skips `node_modules`, `.venv`, etc.
- **Files:** `src/educode_agent/rag/indexer.py`, `tests/unit/test_indexer_full.py`
- **Commit:** `feat(rag): add full repository indexer (CA-055)`

---

### CA-056 — Implement in-memory semantic cache fallback
- **Size:** S | **Priority:** P1 | **Depends on:** CA-051
- **Description:** `rag/cache.py`: cache query embedding → results; LRU eviction.
- **Acceptance criteria:**
  - Cache hit returns without Qdrant call
- **Files:** `src/educode_agent/rag/cache.py`, `tests/unit/test_rag_cache.py`
- **Commit:** `feat(rag): add in-memory semantic cache (CA-056)`

---

### CA-057 — Implement Redis semantic cache (optional backend)
- **Size:** S | **Priority:** P2 | **Depends on:** CA-056
- **Description:** Redis backend when `REDIS_URL` set; fall back to in-memory on connection failure.
- **Acceptance criteria:**
  - Graceful fallback tested
- **Files:** `src/educode_agent/rag/cache.py`
- **Commit:** `feat(rag): add optional redis semantic cache (CA-057)`

---

### CA-058 — Implement vector retriever (HNSW top-20)
- **Size:** S | **Priority:** P0 | **Depends on:** CA-052, CA-051
- **Description:** `rag/retriever.py`: embed query → Qdrant search top-20.
- **Acceptance criteria:**
  - Returns scored chunks with metadata
- **Files:** `src/educode_agent/rag/retriever.py`, `tests/unit/test_retriever.py`
- **Commit:** `feat(rag): add vector retriever (CA-058)`

---

### CA-059 — Implement cross-encoder reranker (top-5)
- **Size:** S | **Priority:** P1 | **Depends on:** CA-058
- **Description:** Rerank with `ms-marco-MiniLM-L-6-v2`; return top-5.
- **Acceptance criteria:**
  - Order changes vs vector-only baseline in fixture test
- **Files:** `src/educode_agent/rag/retriever.py`, `tests/unit/test_reranker.py`
- **Commit:** `feat(rag): add cross-encoder reranking (CA-059)`

---

### CA-060 — Implement `rag_search` tool
- **Size:** S | **Priority:** P0 | **Depends on:** CA-059, CA-056, CA-023
- **Description:** Agent-facing tool: query → cache → retrieve → rerank → formatted context string.
- **Acceptance criteria:**
  - Registered for all agent roles
  - Injection scanner run on results (CA-039)
- **Files:** `src/educode_agent/tools/search.py`, `tests/unit/test_rag_search_tool.py`
- **Commit:** `feat(tools): add rag_search tool (CA-060)`

---

### CA-061 — Implement blue-green index swap
- **Size:** M | **Priority:** P2 | **Depends on:** CA-052
- **Description:** `rag/blue_green.py`: build `collection_blue`, swap alias to active with zero downtime.
- **Acceptance criteria:**
  - Integration test swaps without losing search
- **Files:** `src/educode_agent/rag/blue_green.py`, `tests/integration/test_blue_green.py`
- **Commit:** `feat(rag): add blue-green index swap (CA-061)`

---

### CA-062 — Implement drift detector stub
- **Size:** S | **Priority:** P2 | **Depends on:** CA-053
- **Description:** `rag/drift_detector.py`: compare manifest hashes vs disk; report drift %.
- **Acceptance criteria:**
  - Flags when >5% files stale
- **Files:** `src/educode_agent/rag/drift_detector.py`, `tests/unit/test_drift_detector.py`
- **Commit:** `feat(rag): add index drift detector (CA-062)`

---

## E07 — Skills layer

### CA-063 — Define Skill Pydantic models
- **Size:** S | **Priority:** P0 | **Depends on:** CA-005
- **Description:** `skills/models.py`: name, system_prompt, tool_allowlist, mcp_requirements, model_overrides, context_injections.
- **Acceptance criteria:**
  - Validation rejects empty name
- **Files:** `src/educode_agent/skills/models.py`, `tests/unit/test_skill_models.py`
- **Commit:** `feat(skills): add skill pydantic models (CA-063)`

---

### CA-064 — Implement skill YAML validator
- **Size:** S | **Priority:** P0 | **Depends on:** CA-063
- **Description:** `skills/validator.py`: parse YAML → Skill; helpful errors.
- **Acceptance criteria:**
  - Valid/invalid fixtures tested
- **Files:** `src/educode_agent/skills/validator.py`, `tests/unit/test_skill_validator.py`
- **Commit:** `feat(skills): add skill yaml validator (CA-064)`

---

### CA-065 — Ship built-in `coding_agent.yaml` skill
- **Size:** XS | **Priority:** P0 | **Depends on:** CA-064
- **Description:** Default general-purpose skill in `skills/builtin/`.
- **Acceptance criteria:**
  - Loads via validator
- **Files:** `src/educode_agent/skills/builtin/coding_agent.yaml`
- **Commit:** `feat(skills): add default coding_agent skill (CA-065)`

---

### CA-066 — Implement `SkillManager.load` with user override path
- **Size:** S | **Priority:** P0 | **Depends on:** CA-064, CA-013
- **Description:** Search `~/.educode/skills/` then builtin; user overrides builtin on name conflict.
- **Acceptance criteria:**
  - User skill shadows builtin in test
- **Files:** `src/educode_agent/skills/manager.py`, `tests/unit/test_skill_manager.py`
- **Commit:** `feat(skills): add skill manager load with overrides (CA-066)`

---

### CA-067 — Implement `SkillManager.list` and `activate`
- **Size:** S | **Priority:** P1 | **Depends on:** CA-066, CA-012
- **Description:** List skills with source; write active skill to project config.
- **Acceptance criteria:**
  - `activate` updates config.yaml
- **Files:** `src/educode_agent/skills/manager.py`
- **Commit:** `feat(skills): add list and activate (CA-067)`

---

### CA-068 — Implement `build_prompt` with skill injection
- **Size:** S | **Priority:** P0 | **Depends on:** CA-063
- **Description:** Merge base agent prompt + skill system_prompt + context_injections.
- **Acceptance criteria:**
  - Deterministic merge order tested
- **Files:** `src/educode_agent/skills/prompt_builder.py`, `tests/unit/test_prompt_builder.py`
- **Commit:** `feat(skills): add prompt builder with skill injection (CA-068)`

---

### CA-069 — Apply skill tool allowlist and model overrides
- **Size:** S | **Priority:** P0 | **Depends on:** CA-066, CA-023
- **Description:** Filter tools and resolve per-agent model via `init_chat_model(skill.model_overrides.get("coder", default))` — model strings like `"openai:gpt-4o"`.
- **Acceptance criteria:**
  - Reviewer gets cheaper model when skill specifies override
  - Uses `init_chat_model`, not `ChatOpenAI`
- **Files:** `src/educode_agent/skills/applicator.py`, `tests/unit/test_skill_applicator.py`
- **Commit:** `feat(skills): apply tool allowlist and model overrides (CA-069)`

---

### CA-070 — Add remaining built-in skills (django, fastapi, reviewer, test_writer, refactor)
- **Size:** S | **Priority:** P2 | **Depends on:** CA-065
- **Description:** Ship YAML files per architecture §4b.
- **Acceptance criteria:**
  - All load without validation errors
- **Files:** `src/educode_agent/skills/builtin/*.yaml`
- **Commit:** `feat(skills): add built-in specialist skill catalogue (CA-070)`

---

### CA-071 — Implement `educode skill list/create/edit/activate`
- **Size:** M | **Priority:** P1 | **Depends on:** CA-067, CA-021
- **Description:** CLI for skill management; create opens template (no $EDITOR integration required on Windows—support `--path`).
- **Acceptance criteria:**
  - `skill list` highlights active skill
  - `skill create` writes valid YAML
- **Files:** `src/educode_agent/cli/commands/skill.py`, `tests/unit/test_skill_cli.py`
- **Commit:** `feat(cli): add skill management commands (CA-071)`

---

### CA-072 — Support `--skill` flag on `educode run`
- **Size:** XS | **Priority:** P1 | **Depends on:** CA-069, CA-017
- **Description:** One-off skill override without changing config.
- **Acceptance criteria:**
  - Flag overrides active skill for single run
- **Files:** `src/educode_agent/cli/commands/run.py`
- **Commit:** `feat(cli): add --skill flag to run command (CA-072)`

---

## E08 — MCP integration

### CA-073 — Implement MCP stdio client wrapper
- **Size:** M | **Priority:** P1 | **Depends on:** CA-005
- **Description:** `mcp/client.py`: spawn subprocess, `tools/list`, `tools/call` via MCP SDK.
- **Acceptance criteria:**
  - Integration test with mock MCP server fixture
- **Files:** `src/educode_agent/mcp/client.py`, `tests/integration/test_mcp_client.py`
- **Commit:** `feat(mcp): add stdio mcp client wrapper (CA-073)`

---

### CA-074 — Implement `mcp_schema_to_langchain_tool` adapter
- **Size:** S | **Priority:** P1 | **Depends on:** CA-073
- **Description:** `mcp/adapters.py`: convert MCP tool schema to LangChain `BaseTool` / `tool`-compatible callable for `create_agent`.
- **Acceptance criteria:**
  - Required params enforced
- **Files:** `src/educode_agent/mcp/adapters.py`, `tests/unit/test_mcp_adapters.py`
- **Commit:** `feat(mcp): add mcp to langchain tool adapter (CA-074)`

---

### CA-075 — Implement `mcps.json` schema and loader
- **Size:** S | **Priority:** P1 | **Depends on:** CA-012
- **Description:** Parse `.educode/mcps.json` with env var substitution `${VAR}`.
- **Acceptance criteria:**
  - Invalid config raises typed error
- **Files:** `src/educode_agent/mcp/config.py`, `tests/unit/test_mcp_config.py`
- **Commit:** `feat(mcp): add mcps.json loader (CA-075)`

---

### CA-076 — Implement `MCPManager.connect_all`
- **Size:** M | **Priority:** P1 | **Depends on:** CA-073, CA-074, CA-075, CA-023
- **Description:** Connect enabled servers; register tools with source + agent_allowlist.
- **Acceptance criteria:**
  - Disabled servers skipped
  - Failed server logs warning, doesn't crash startup
- **Files:** `src/educode_agent/mcp/manager.py`, `tests/unit/test_mcp_manager.py`
- **Commit:** `feat(mcp): add mcp manager connect_all (CA-076)`

---

### CA-077 — Implement `registry_bridge` for MCP tools
- **Size:** XS | **Priority:** P1 | **Depends on:** CA-076
- **Description:** Thin bridge from MCPManager to ToolRegistry.
- **Acceptance criteria:**
  - MCP tools appear in `ToolRegistry.all()`
- **Files:** `src/educode_agent/mcp/registry_bridge.py`
- **Commit:** `feat(mcp): bridge mcp tools to registry (CA-077)`

---

### CA-078 — Implement `educode mcp list/add/remove/enable/disable`
- **Size:** M | **Priority:** P2 | **Depends on:** CA-075, CA-021
- **Description:** CLI management of MCP servers.
- **Acceptance criteria:**
  - `mcp add` updates mcps.json
- **Files:** `src/educode_agent/cli/commands/mcp.py`, `tests/unit/test_mcp_cli.py`
- **Commit:** `feat(cli): add mcp management commands (CA-078)`

---

### CA-079 — Implement `educode mcp test`
- **Size:** S | **Priority:** P2 | **Depends on:** CA-076
- **Description:** Start server, list tools, print table, exit.
- **Acceptance criteria:**
  - Works with disabled mock server in tests
- **Files:** `src/educode_agent/cli/commands/mcp.py`
- **Commit:** `feat(cli): add mcp test command (CA-079)`

---

### CA-080 — Implement plugin auto-loader (`~/.educode/plugins/`)
- **Size:** S | **Priority:** P2 | **Depends on:** CA-023
- **Description:** Import plugin modules; register tools they expose.
- **Acceptance criteria:**
  - Sample plugin registers tool in test
- **Files:** `src/educode_agent/tools/plugins.py`, `tests/unit/test_plugins.py`
- **Commit:** `feat(tools): add plugin auto-loader (CA-080)`

---

### CA-081 — Implement `web_search` tool (Tavily)
- **Size:** S | **Priority:** P2 | **Depends on:** CA-023, CA-039
- **Description:** `tools/search.py`: Tavily API wrapper with injection scan on results.
- **Acceptance criteria:**
  - Mocked API test
  - Graceful error when API key missing
- **Files:** `src/educode_agent/tools/search.py`
- **Commit:** `feat(tools): add tavily web_search tool (CA-081)`

---

### CA-082 — Gate MCP write tools behind approval
- **Size:** S | **Priority:** P1 | **Depends on:** CA-076, CA-038
- **Description:** Mark network mutating MCP tools as requiring approval.
- **Acceptance criteria:**
  - `github_create_pr` triggers approval flow
- **Files:** `src/educode_agent/mcp/manager.py`, `src/educode_agent/tools/approval.py`
- **Commit:** `feat(mcp): gate mutating mcp tools behind approval (CA-082)`

---

## E09 — Agent orchestration

> All agents are built with **`create_agent`** + **`init_chat_model`**. Sub-agents are wrapped as `tool` callables for the supervisor. No LangGraph `StateGraph` code in this epic.

### CA-083 — Implement `build_agent` factory
- **Size:** S | **Priority:** P0 | **Depends on:** CA-041, CA-042, CA-069
- **Description:** `agents/base.py`: `build_agent(role, skill, tools, *, middleware=())` → `create_agent(model=init_chat_model(...), tools=..., system_prompt=..., checkpointer=get_checkpointer(), middleware=middleware)`. Single shared checkpointer instance per session.
- **Acceptance criteria:**
  - Returns LangChain agent graph from `create_agent`
  - Invoke signature: `agent.invoke({"messages": [...]}, config=build_agent_config(thread_id))`
- **Files:** `src/educode_agent/agents/base.py`, `tests/unit/test_build_agent.py`
- **Commit:** `feat(agents): add build_agent factory with create_agent (CA-083)`

---

### CA-084 — Implement planner agent module
- **Size:** S | **Priority:** P0 | **Depends on:** CA-083
- **Description:** `agents/planner.py`: read-only tools, planning system prompt.
- **Acceptance criteria:**
  - Invokes with mocked LLM returning plan text
- **Files:** `src/educode_agent/agents/planner.py`, `tests/unit/test_planner_agent.py`
- **Commit:** `feat(agents): add planner agent (CA-084)`

---

### CA-085 — Implement coder agent module
- **Size:** S | **Priority:** P0 | **Depends on:** CA-083, CA-026
- **Description:** `agents/coder.py`: read, rag, staged write tools.
- **Acceptance criteria:**
  - Mocked test stages a file change
- **Files:** `src/educode_agent/agents/coder.py`, `tests/unit/test_coder_agent.py`
- **Commit:** `feat(agents): add coder agent (CA-085)`

---

### CA-086 — Implement reviewer agent module
- **Size:** S | **Priority:** P0 | **Depends on:** CA-083
- **Description:** `agents/reviewer.py`: read-only; structured feedback format in prompt.
- **Acceptance criteria:**
  - No write tools registered
- **Files:** `src/educode_agent/agents/reviewer.py`, `tests/unit/test_reviewer_agent.py`
- **Commit:** `feat(agents): add reviewer agent (CA-086)`

---

### CA-087 — Implement runner agent module
- **Size:** S | **Priority:** P0 | **Depends on:** CA-083, CA-034
- **Description:** `agents/runner.py`: sandbox terminal execution.
- **Acceptance criteria:**
  - Mocked test runs pytest command
- **Files:** `src/educode_agent/agents/runner.py`, `tests/unit/test_runner_agent.py`
- **Commit:** `feat(agents): add runner agent (CA-087)`

---

### CA-088 — Implement fixer agent module
- **Size:** S | **Priority:** P1 | **Depends on:** CA-085, CA-087
- **Description:** `agents/fixer.py`: diagnose test failures, propose patches.
- **Acceptance criteria:**
  - Uses runner + staged writes
- **Files:** `src/educode_agent/agents/fixer.py`, `tests/unit/test_fixer_agent.py`
- **Commit:** `feat(agents): add fixer agent (CA-088)`

---

### CA-089 — Wrap sub-agents as `tool` functions
- **Size:** M | **Priority:** P0 | **Depends on:** CA-084 – CA-088
- **Description:** `planner_tool`, `coder_tool`, etc. per architecture §4. Each `@tool` invokes a `create_agent` instance via `build_agent` and returns last assistant message content from `result["messages"]`.
- **Acceptance criteria:**
  - Uses `from langchain.tools import tool`
  - No `agent.run()` — only `invoke({"messages": ...})`
- **Files:** `src/educode_agent/agents/subagent_tools.py`, `tests/unit/test_subagent_tools.py`
- **Commit:** `feat(agents): wrap sub-agents as tools (CA-089)`

---

### CA-090 — Implement supervisor agent
- **Size:** M | **Priority:** P0 | **Depends on:** CA-089, CA-038
- **Description:** `agents/supervisor.py`: `create_agent` with sub-agent tools + `approval_tool`, shared checkpointer, skill-injected `system_prompt`.
- **Acceptance criteria:**
  - Mocked multi-step tool call sequence works via `invoke`
- **Files:** `src/educode_agent/agents/supervisor.py`, `tests/integration/test_supervisor_flow.py`
- **Commit:** `feat(agents): add supervisor agent (CA-090)`

---

### CA-091 — Verify checkpointer persistence across supervisor invoke
- **Size:** S | **Priority:** P0 | **Depends on:** CA-090, CA-041
- **Description:** Ensure supervisor uses shared `SqliteSaver` checkpointer — persistence is automatic per LangChain v1; add test that second invoke with same `thread_id` includes prior tool calls in `result["messages"]`. Remove any manual `save_context` / custom SQLite message code.
- **Acceptance criteria:**
  - Checkpoint DB has state after invoke (no hand-rolled message tables)
- **Files:** `tests/integration/test_supervisor_persistence.py`
- **Commit:** `test(agents): verify supervisor checkpointer persistence (CA-091)`

---

### CA-092 — Implement revision loop guard via prompt + history scan
- **Size:** S | **Priority:** P1 | **Depends on:** CA-090
- **Description:** Supervisor prompt instructs escalation after 2 coder/reviewer cycles; helper counts pairs.
- **Acceptance criteria:**
  - Unit test detects third cycle triggers escalation flag
- **Files:** `src/educode_agent/agents/supervisor.py`, `tests/unit/test_revision_guard.py`
- **Commit:** `feat(agents): add revision loop guard (CA-092)`

---

### CA-093 — Implement `educode run` single-task mode
- **Size:** M | **Priority:** P0 | **Depends on:** CA-090, CA-045, CA-072
- **Description:** Wire CLI: create session → load skill/MCP → `supervisor.invoke({"messages": [{"role":"user","content": task}]}, config=session.agent_config)`.
- **Acceptance criteria:**
  - End-to-end with mocked LLM passes
  - Prints completion panel
- **Files:** `src/educode_agent/cli/commands/run.py`, `tests/integration/test_run_command.py`
- **Commit:** `feat(cli): implement single-task run command (CA-093)`

---

### CA-094 — Implement session resume on interrupt (SIGINT handler)
- **Size:** M | **Priority:** P0 | **Depends on:** CA-091
- **Description:** On Ctrl+C during `educode run`: flush manifest/session metadata, print resume hint. Re-run uses same `thread_id` — checkpointer restores state on next `invoke` (no manual message injection).
- **Acceptance criteria:**
  - Second run with same `thread_id` continues conversation (mocked LLM test)
- **Files:** `src/educode_agent/cli/commands/run.py`, `src/educode_agent/memory/session.py`
- **Commit:** `feat(cli): add sigint handling and checkpointer resume (CA-094)`

---

### CA-095 — Implement `educode chat` REPL (basic, no Textual yet)
- **Size:** M | **Priority:** P1 | **Depends on:** CA-090
- **Description:** Simple input loop calling supervisor; Rich markdown output.
- **Acceptance criteria:**
  - Multi-turn conversation persists in session
- **Files:** `src/educode_agent/cli/commands/chat.py`, `tests/integration/test_chat_command.py`
- **Commit:** `feat(cli): add basic chat repl (CA-095)`

---

### CA-096 — Implement streaming via `agent.stream_events`
- **Size:** M | **Priority:** P1 | **Depends on:** CA-093
- **Description:** Stream agent activity to terminal via `agent.stream_events(...)` (LangChain v1 streaming API) + Rich `Live`. Do not use deprecated executor streaming APIs.
- **Acceptance criteria:**
  - Partial tokens / tool events visible during run
- **Files:** `src/educode_agent/cli/commands/run.py`, `cli/ui/progress.py`
- **Commit:** `feat(cli): add stream_events agent output (CA-096)`

---

### CA-097 — Implement planner `response_format` for story lists
- **Size:** M | **Priority:** P1 | **Depends on:** CA-084, CA-060
- **Description:** Planner `create_agent(..., response_format=StoryList)` (Pydantic model). Read `result["structured_response"]` — not `with_structured_output` on chat model.
- **Acceptance criteria:**
  - Returns typed `StoryList` from mocked invoke
- **Files:** `src/educode_agent/agents/planner.py`, `tests/unit/test_planner_stories.py`
- **Commit:** `feat(agents): add response_format story list planning (CA-097)`

---

### CA-098 — Integration test: full HITL approval flow
- **Size:** M | **Priority:** P0 | **Depends on:** CA-093, CA-038
- **Description:** `tests/integration/test_hitl_approval.py`: staged write → approval → commit → runner.
- **Acceptance criteria:**
  - Simulated user approves; files committed
- **Files:** `tests/integration/test_hitl_approval.py`
- **Commit:** `test(agents): add hitl approval integration test (CA-098)`

---

## E10 — Terminal UI

### CA-099 — Implement `IndexingProgress` bar
- **Size:** S | **Priority:** P1 | **Depends on:** CA-055
- **Description:** `cli/ui/progress.py`: files/sec progress for indexing.
- **Acceptance criteria:**
  - Renders in test with fake callback
- **Files:** `src/educode_agent/cli/ui/progress.py`, `tests/unit/test_progress.py`
- **Commit:** `feat(ui): add indexing progress bar (CA-099)`

---

### CA-100 — Implement `AgentSpinner` with action labels
- **Size:** S | **Priority:** P1 | **Depends on:** CA-016
- **Description:** Per-agent spinner showing current action.
- **Acceptance criteria:**
  - Updates label without crashing Live display
- **Files:** `src/educode_agent/cli/ui/progress.py`
- **Commit:** `feat(ui): add agent spinner component (CA-100)`

---

### CA-101 — Implement `TokenBudgetBar`
- **Size:** S | **Priority:** P1 | **Depends on:** CA-109
- **Description:** Live budget consumption bar in terminal.
- **Acceptance criteria:**
  - Reflects session token usage
- **Files:** `src/educode_agent/cli/ui/progress.py`
- **Commit:** `feat(ui): add token budget bar (CA-101)`

---

### CA-102 — Implement `approval_panel` UI
- **Size:** S | **Priority:** P1 | **Depends on:** CA-019, CA-028
- **Description:** Rich panel for HITL with file list and diff option.
- **Acceptance criteria:**
  - Matches architecture mockup fields
- **Files:** `src/educode_agent/cli/ui/panels.py`
- **Commit:** `feat(ui): add approval panel (CA-102)`

---

### CA-103 — Wire UI panels into `educode run` flow
- **Size:** S | **Priority:** P1 | **Depends on:** CA-093, CA-102, CA-100
- **Description:** Replace plain print with structured panels for each agent phase.
- **Acceptance criteria:**
  - Run command uses panels for planner/coder/reviewer/runner
- **Files:** `src/educode_agent/cli/commands/run.py`
- **Commit:** `feat(ui): wire panels into run command (CA-103)`

---

### CA-104 — Implement Textual `layout.py` skeleton for chat mode
- **Size:** M | **Priority:** P2 | **Depends on:** CA-095
- **Description:** Split layout: thoughts left, file preview right, input bottom.
- **Acceptance criteria:**
  - App launches and accepts input in integration test
- **Files:** `src/educode_agent/cli/ui/layout.py`, `tests/integration/test_textual_layout.py`
- **Commit:** `feat(ui): add textual chat layout skeleton (CA-104)`

---

### CA-105 — Add keyboard shortcuts to chat TUI
- **Size:** S | **Priority:** P2 | **Depends on:** CA-104
- **Description:** Ctrl+C cancel, Ctrl+D diff, Ctrl+S status.
- **Acceptance criteria:**
  - Shortcuts trigger documented actions
- **Files:** `src/educode_agent/cli/ui/layout.py`
- **Commit:** `feat(ui): add chat tui keyboard shortcuts (CA-105)`

---

### CA-106 — Implement `project_panel.py` for long-running status view
- **Size:** S | **Priority:** P1 | **Depends on:** CA-117
- **Description:** Rich board: story list, progress bar, costs (architecture §11).
- **Acceptance criteria:**
  - Renders sample manifest correctly
- **Files:** `src/educode_agent/cli/ui/project_panel.py`, `tests/unit/test_project_panel.py`
- **Commit:** `feat(ui): add project progress panel (CA-106)`

---

### CA-107 — Enhance `educode status` with sessions + projects dashboard
- **Size:** S | **Priority:** P1 | **Depends on:** CA-045, CA-106
- **Description:** Show active sessions, token usage, manifest progress.
- **Acceptance criteria:**
  - Status command uses Rich tables
- **Files:** `src/educode_agent/cli/commands/status.py`, `tests/unit/test_status_cli.py`
- **Commit:** `feat(cli): implement status dashboard (CA-107)`

---

### CA-108 — Add syntax-highlighted `diff_panel` for chat/run
- **Size:** S | **Priority:** P2 | **Depends on:** CA-028
- **Description:** Use Rich Syntax for unified diff display.
- **Acceptance criteria:**
  - Python diff highlights correctly
- **Files:** `src/educode_agent/cli/ui/panels.py`
- **Commit:** `feat(ui): add syntax highlighted diff panel (CA-108)`

---

## E11 — Observability

### CA-109 — Implement cost tracker (per-call + session rollup)
- **Size:** S | **Priority:** P0 | **Depends on:** CA-045
- **Description:** `observability/cost_tracker.py`: token × price; budget guard raises when exceeded.
- **Acceptance criteria:**
  - `cost_so_far()` accurate to mocked usage
  - Hard stop saves checkpoint before exit
- **Files:** `src/educode_agent/observability/cost_tracker.py`, `tests/unit/test_cost_tracker.py`
- **Commit:** `feat(obs): add cost tracker and budget guard (CA-109)`

---

### CA-110 — Wire cost tracker into LLM calls
- **Size:** S | **Priority:** P0 | **Depends on:** CA-109, CA-083
- **Description:** Use LangChain callback / `AIMessage.usage_metadata` from `invoke` results to increment session cost. Works with `init_chat_model` instances.
- **Acceptance criteria:**
  - Session totals increment after invoke
- **Files:** `src/educode_agent/agents/base.py`, `observability/cost_tracker.py`
- **Commit:** `feat(obs): wire cost tracking into llm calls (CA-110)`

---

### CA-111 — Enable LangSmith tracing via env
- **Size:** S | **Priority:** P1 | **Depends on:** CA-010
- **Description:** `observability/tracer.py`: configure LangSmith when `LANGCHAIN_API_KEY` set.
- **Acceptance criteria:**
  - No-op when key absent; does not break runs
- **Files:** `src/educode_agent/observability/tracer.py`, `tests/unit/test_tracer.py`
- **Commit:** `feat(obs): add langsmith tracing setup (CA-111)`

---

### CA-112 — Add OpenTelemetry export (opt-in)
- **Size:** M | **Priority:** P2 | **Depends on:** CA-111
- **Description:** OTEL SDK exporter behind config flag.
- **Acceptance criteria:**
  - Exporter initializes without network when disabled
- **Files:** `src/educode_agent/observability/tracer.py`
- **Commit:** `feat(obs): add optional opentelemetry export (CA-112)`

---

### CA-113 — Implement Prometheus metrics endpoint (opt-in)
- **Size:** M | **Priority:** P2 | **Depends on:** CA-109
- **Description:** `observability/metrics.py`: counters/histograms for latency, cost, success rate.
- **Acceptance criteria:**
  - `/metrics` served when enabled
- **Files:** `src/educode_agent/observability/metrics.py`, `tests/unit/test_metrics.py`
- **Commit:** `feat(obs): add optional prometheus metrics (CA-113)`

---

### CA-114 — Implement LLM-as-judge evaluator (post-task)
- **Size:** M | **Priority:** P2 | **Depends on:** CA-093
- **Description:** `observability/evaluator.py`: 1–5 rubric score after task completion.
- **Acceptance criteria:**
  - Mocked judge returns structured score
  - Opt-in via config
- **Files:** `src/educode_agent/observability/evaluator.py`, `tests/unit/test_evaluator.py`
- **Commit:** `feat(obs): add llm-as-judge evaluator (CA-114)`

---

### CA-115 — Display trace URL and cost in completion panel
- **Size:** XS | **Priority:** P1 | **Depends on:** CA-020, CA-111, CA-110
- **Description:** Pull LangSmith trace link + session cost into final UI.
- **Acceptance criteria:**
  - Completion panel shows cost and trace when available
- **Files:** `src/educode_agent/cli/ui/panels.py`, `cli/commands/run.py`
- **Commit:** `feat(ui): show trace url and cost in completion panel (CA-115)`

---

### CA-116 — Add memory semantic store for learned patterns (Qdrant)
- **Size:** M | **Priority:** P2 | **Depends on:** CA-048, CA-052
- **Description:** `memory/semantic.py`: store/retrieve task outcomes.
- **Acceptance criteria:**
  - Save outcome; retrieve on similar task description
- **Files:** `src/educode_agent/memory/semantic.py`, `tests/unit/test_semantic_memory.py`
- **Commit:** `feat(memory): add semantic memory collection (CA-116)`

---

## E12 — Long-running projects

### CA-117 — Define task manifest Pydantic models
- **Size:** S | **Priority:** P1 | **Depends on:** CA-005
- **Description:** `tasks/models.py`: Manifest, Story, StoryStatus, StoryResult, depends_on.
- **Acceptance criteria:**
  - JSON schema matches architecture §11
- **Files:** `src/educode_agent/tasks/models.py`, `tests/unit/test_task_models.py`
- **Commit:** `feat(tasks): add manifest pydantic models (CA-117)`

---

### CA-118 — Implement atomic manifest read/write
- **Size:** S | **Priority:** P1 | **Depends on:** CA-117, CA-011
- **Description:** Write to `.tmp.json` then `os.replace`; load validates schema.
- **Acceptance criteria:**
  - Crash mid-write leaves old manifest intact
- **Files:** `src/educode_agent/tasks/manifest_manager.py`, `tests/unit/test_manifest_io.py`
- **Commit:** `feat(tasks): add atomic manifest persistence (CA-118)`

---

### CA-119 — Implement `ManifestManager.create/load/find_active`
- **Size:** S | **Priority:** P1 | **Depends on:** CA-118
- **Description:** CRUD basics for `.educode/tasks/{manifest_id}.json`.
- **Acceptance criteria:**
  - `find_active` returns in-progress manifest
- **Files:** `src/educode_agent/tasks/manifest_manager.py`, `tests/unit/test_manifest_manager.py`
- **Commit:** `feat(tasks): add manifest manager crud (CA-119)`

---

### CA-120 — Implement `next_ready_story` with topological sort
- **Size:** M | **Priority:** P1 | **Depends on:** CA-119
- **Description:** Respect `depends_on`; skip completed; detect cycles.
- **Acceptance criteria:**
  - Unit test with dependency graph from architecture §11
- **Files:** `src/educode_agent/tasks/manifest_manager.py`, `tests/unit/test_story_ordering.py`
- **Commit:** `feat(tasks): add dependency-aware story ordering (CA-120)`

---

### CA-121 — Implement `set_status`, `complete`, `fail`, `skip`
- **Size:** S | **Priority:** P1 | **Depends on:** CA-119
- **Description:** State transitions per story state machine; immediate disk write.
- **Acceptance criteria:**
  - All transitions persist correctly
- **Files:** `src/educode_agent/tasks/manifest_manager.py`
- **Commit:** `feat(tasks): add story status transitions (CA-121)`

---

### CA-122 — Implement `StoryExecutor` loop skeleton
- **Size:** M | **Priority:** P1 | **Depends on:** CA-120, CA-090
- **Description:** `agents/executor.py`: while pending stories → pick next → run supervisor.
- **Acceptance criteria:**
  - Mocked supervisor completes two-story manifest
- **Files:** `src/educode_agent/agents/executor.py`, `tests/integration/test_story_executor.py`
- **Commit:** `feat(tasks): add story executor loop (CA-122)`

---

### CA-123 — Register SIGINT handler in StoryExecutor
- **Size:** S | **Priority:** P1 | **Depends on:** CA-122, CA-094
- **Description:** On interrupt: save last_action, checkpoint, atomic manifest write.
- **Acceptance criteria:**
  - Simulated SIGINT leaves resumable state
- **Files:** `src/educode_agent/agents/executor.py`
- **Commit:** `feat(tasks): add sigint handling to story executor (CA-123)`

---

### CA-124 — Implement per-story `thread_id` and resume detection
- **Size:** S | **Priority:** P1 | **Depends on:** CA-122, CA-042
- **Description:** `thread_id = f"{manifest_id}:{story_id}"` in `config["configurable"]`. Resume if story `in_progress` and checkpointer has state for that thread. No checkpoint → reset story to `pending`.
- **Acceptance criteria:**
  - Resume path uses same `thread_id` on `supervisor.invoke`
  - No manual `chat_history` injection
- **Files:** `src/educode_agent/agents/executor.py`
- **Commit:** `feat(tasks): add per-story checkpointer resume (CA-124)`

---

### CA-125 — Implement `educode plan` (dry-run decomposition)
- **Size:** M | **Priority:** P1 | **Depends on:** CA-097, CA-119
- **Description:** Run planner → write manifest → stop before execution.
- **Acceptance criteria:**
  - Creates manifest JSON with stories
  - Does not invoke supervisor
- **Files:** `src/educode_agent/cli/commands/plan.py`, `tests/integration/test_plan_command.py`
- **Commit:** `feat(cli): implement plan dry-run command (CA-125)`

---

### CA-126 — Wire project mode into `educode run`
- **Size:** M | **Priority:** P1 | **Depends on:** CA-122, CA-125
- **Description:** Large task → plan if needed → StoryExecutor; small task → existing single-task path.
- **Acceptance criteria:**
  - Heuristic or `--project` flag selects mode
  - Auto-resume existing manifest
- **Files:** `src/educode_agent/cli/commands/run.py`
- **Commit:** `feat(cli): add project mode to run command (CA-126)`

---

### CA-127 — Implement `educode story skip/retry/show/edit`
- **Size:** M | **Priority:** P2 | **Depends on:** CA-121, CA-022
- **Description:** Story management CLI per architecture §11.
- **Acceptance criteria:**
  - `retry` resets failed story to pending
- **Files:** `src/educode_agent/cli/commands/story.py`, `tests/unit/test_story_cli.py`
- **Commit:** `feat(cli): add story management commands (CA-127)`

---

### CA-128 — Add per-story HITL gate before execution
- **Size:** S | **Priority:** P1 | **Depends on:** CA-122, CA-102
- **Description:** Show story panel; user approves/skips each story before supervisor runs.
- **Acceptance criteria:**
  - Skip marks story skipped and continues
- **Files:** `src/educode_agent/agents/executor.py`
- **Commit:** `feat(tasks): add per-story hitl gate (CA-128)`

---

### CA-129 — Record per-story results (files, tests, tokens)
- **Size:** S | **Priority:** P1 | **Depends on:** CA-121, CA-109
- **Description:** On complete: populate files_created/modified, tests_passed, tokens_used.
- **Acceptance criteria:**
  - Manifest JSON contains result fields after story
- **Files:** `src/educode_agent/agents/executor.py`, `tasks/manifest_manager.py`
- **Commit:** `feat(tasks): record per-story execution results (CA-129)`

---

### CA-130 — Integration test: interrupt and resume multi-story project
- **Size:** M | **Priority:** P1 | **Depends on:** CA-123, CA-124, CA-126
- **Description:** Full test: 3-story manifest, interrupt story 2, resume completes 2 and 3.
- **Acceptance criteria:**
  - All stories reach completed without re-running story 1
- **Files:** `tests/integration/test_project_resume.py`
- **Commit:** `test(tasks): add project interrupt resume integration test (CA-130)`

---

## E13 — Init & distribution

### CA-131 — Implement `educode init` (config + directories)
- **Size:** S | **Priority:** P0 | **Depends on:** CA-011, CA-012, CA-017
- **Description:** Create `.educode/`, default config, suggest `.gitignore` entry.
- **Acceptance criteria:**
  - `educode init` idempotent on second run
- **Files:** `src/educode_agent/cli/commands/init.py`, `tests/integration/test_init_command.py`
- **Commit:** `feat(cli): implement init command setup (CA-131)`

---

### CA-132 — Wire indexing into `educode init`
- **Size:** M | **Priority:** P0 | **Depends on:** CA-131, CA-055, CA-099
- **Description:** Full repo index with progress bar; write rag_manifest.
- **Acceptance criteria:**
  - Sample repo indexed; Qdrant contains chunks
- **Files:** `src/educode_agent/cli/commands/init.py`
- **Commit:** `feat(cli): add codebase indexing to init (CA-132)`

---

### CA-133 — Validate `OPENAI_API_KEY` on init
- **Size:** XS | **Priority:** P1 | **Depends on:** CA-131
- **Description:** Clear error + setup instructions if missing.
- **Acceptance criteria:**
  - Missing key shows actionable message
- **Files:** `src/educode_agent/cli/commands/init.py`
- **Commit:** `feat(cli): validate openai api key on init (CA-133)`

---

### CA-134 — Add git post-commit hook installer script
- **Size:** S | **Priority:** P2 | **Depends on:** CA-055
- **Description:** `scripts/install_git_hook.sh` + `scripts/update_rag_index.py` for incremental index.
- **Acceptance criteria:**
  - Hook script invokes incremental indexer
- **Files:** `scripts/install_git_hook.sh`, `scripts/update_rag_index.py`
- **Commit:** `feat(rag): add git hook for incremental indexing (CA-134)`

---

### CA-135 — Invoke hook installer from `educode init`
- **Size:** XS | **Priority:** P2 | **Depends on:** CA-134, CA-131
- **Description:** Optional `--no-hooks` flag; default installs hook.
- **Acceptance criteria:**
  - Hook file exists in `.git/hooks/post-commit` after init
- **Files:** `src/educode_agent/cli/commands/init.py`
- **Commit:** `feat(cli): offer git hook install on init (CA-135)`

---

### CA-136 — Finalize Poetry package metadata and build
- **Size:** S | **Priority:** P1 | **Depends on:** CA-002
- **Description:** Complete `[tool.poetry]` metadata: description, authors, license, classifiers, `[tool.poetry.scripts]`. Verify `poetry build` produces wheel + sdist.
- **Acceptance criteria:**
  - `poetry build` succeeds
  - `poetry run educode --version` works from built env
- **Files:** `pyproject.toml`
- **Commit:** `chore(packaging): finalize poetry package metadata (CA-136)`

---

### CA-137 — Add mypy to CI and fix strict errors in core modules
- **Size:** M | **Priority:** P1 | **Depends on:** CA-007
- **Description:** `poetry run mypy src/educode_agent --strict` in CI; fix surfaced issues incrementally.
- **Acceptance criteria:**
  - CI mypy job passes
- **Files:** `.github/workflows/ci.yml`, assorted type fixes
- **Commit:** `ci: add mypy strict check to ci (CA-137)`

---

### CA-138 — Add release workflow (Poetry publish on tag)
- **Size:** S | **Priority:** P2 | **Depends on:** CA-136
- **Description:** `.github/workflows/release.yml`: on `v*.*.*` tag, `poetry install`, `poetry run pytest`, `poetry build`, `poetry publish` (PyPI trusted publishing or token). Create GitHub Release with artifacts.
- **Acceptance criteria:**
  - Triggers on version tags
- **Files:** `.github/workflows/release.yml`
- **Commit:** `ci: add poetry pypi release workflow (CA-138)`

---

### CA-139 — Add nightly eval workflow skeleton
- **Size:** S | **Priority:** P2 | **Depends on:** CA-141
- **Description:** `.github/workflows/evals.yml` scheduled on main; uses Poetry.
- **Acceptance criteria:**
  - Workflow runs `poetry run pytest tests/evals/` (may skip if no API key)
- **Files:** `.github/workflows/evals.yml`
- **Commit:** `ci: add nightly eval workflow skeleton (CA-139)`

---

### CA-140 — Add Dockerfile for containerized deployment
- **Size:** S | **Priority:** P2 | **Depends on:** CA-136
- **Description:** Multi-stage build installing via Poetry (`poetry install --only main`); non-root user; `educode` entrypoint.
- **Acceptance criteria:**
  - `docker build` succeeds
- **Files:** `Dockerfile`
- **Commit:** `feat(deploy): add dockerfile with poetry (CA-140)`

---

## E14 — Integration & hardening

### CA-141 — Create golden tasks eval dataset (starter set)
- **Size:** M | **Priority:** P2 | **Depends on:** CA-093
- **Description:** `tests/evals/golden_tasks.json`: 10–50 tasks with expected outcomes (start with 10).
- **Acceptance criteria:**
  - Valid JSON schema documented
- **Files:** `tests/evals/golden_tasks.json`, `tests/evals/README.md`
- **Commit:** `test(evals): add golden tasks dataset starter (CA-141)`

---

### CA-142 — Implement eval runner script
- **Size:** M | **Priority:** P2 | **Depends on:** CA-141
- **Description:** `tests/evals/run_evals.py`: run tasks, score pass/fail, output report.
- **Acceptance criteria:**
  - Runs with mocked LLM in CI
- **Files:** `tests/evals/run_evals.py`, `tests/evals/test_run_evals.py`
- **Commit:** `test(evals): add eval runner script (CA-142)`

---

### CA-143 — Add `MemoryManager` orchestrating tiers
- **Size:** M | **Priority:** P2 | **Depends on:** CA-046, CA-048, CA-116
- **Description:** `memory/manager.py`: inject relevant episodic/semantic memory at task start.
- **Acceptance criteria:**
  - Task start prepends retrieved context block
- **Files:** `src/educode_agent/memory/manager.py`, `tests/unit/test_memory_manager.py`
- **Commit:** `feat(memory): add memory manager orchestration (CA-143)`

---

### CA-144 — Enforce context budget split (system/RAG/history/output)
- **Size:** M | **Priority:** P2 | **Depends on:** CA-143, CA-060
- **Description:** Allocate 20/30/30/20 per architecture §3 memory section.
- **Acceptance criteria:**
  - Unit test asserts truncation order
- **Files:** `src/educode_agent/memory/working.py`, `memory/manager.py`
- **Commit:** `feat(memory): enforce context budget allocation (CA-144)`

---

### CA-145 — Add pytest-vcr cassettes for integration tests
- **Size:** M | **Priority:** P1 | **Depends on:** CA-098
- **Description:** Record/replay LLM calls for CI without live API.
- **Acceptance criteria:**
  - Integration tests pass with mock key
- **Files:** `tests/integration/cassettes/`, `tests/conftest.py`
- **Commit:** `test(ci): add pytest-vcr cassettes for integration tests (CA-145)`

---

### CA-146 — Raise CI coverage gate to 80% and fill critical gaps
- **Size:** M | **Priority:** P1 | **Depends on:** CA-008
- **Description:** `poetry run pytest tests/unit/ -v --cov=educode_agent --cov-fail-under=80` in CI; add tests only for uncovered critical paths.
- **Acceptance criteria:**
  - CI coverage ≥ 80%
- **Files:** `.github/workflows/ci.yml`, assorted tests
- **Commit:** `test(ci): enforce 80 percent coverage gate (CA-146)`

---

### CA-147 — Write README quickstart (install → init → run)
- **Size:** S | **Priority:** P1 | **Depends on:** CA-132, CA-093
- **Description:** User-facing quickstart: `poetry install` (contributors) or `pip install educode-agent` (end users post-release); `educode init`; `educode run`.
- **Acceptance criteria:**
  - Documents 4-step flow accurately
- **Files:** `README.md`
- **Commit:** `docs: add readme quickstart (CA-147)`

---

### CA-148 — Write CONTRIBUTING.md for agent/tool extensions
- **Size:** S | **Priority:** P2 | **Depends on:** CA-147
- **Description:** How to add tools, skills, MCP servers, run dev checks via Poetry.
- **Acceptance criteria:**
  - Documents `poetry install --with dev` and `poetry run pytest` workflow
  - Documents LangChain v1 `create_agent` / `init_chat_model` requirement
- **Files:** `CONTRIBUTING.md`
- **Commit:** `docs: add contributing guide (CA-148)`

---

### CA-149 — End-to-end smoke test script (local demo)
- **Size:** M | **Priority:** P1 | **Depends on:** CA-132, CA-093
- **Description:** `scripts/smoke_test.sh`: init sample repo, run trivial task with mocked LLM.
- **Acceptance criteria:**
  - Single command passes in dev environment
- **Files:** `scripts/smoke_test.sh`, `tests/fixtures/sample_repo/`
- **Commit:** `test(e2e): add local smoke test script (CA-149)`

---

### CA-150 — Release v0.1.0 checklist story (tag + verify install)
- **Size:** XS | **Priority:** P2 | **Depends on:** CA-138, CA-147
- **Description:** Manual checklist: `poetry version patch`, tag `v0.1.0`, `poetry publish`, verify `pip install educode-agent`, run smoke test.
- **Acceptance criteria:**
  - Git tag pushed; GitHub release created; install verified
- **Files:** (no code — operational story)
- **Commit:** `chore(release): prepare v0.1.0 release (CA-150)`

---

## Dependency quick reference

```
Foundation:  CA-001 → CA-008  (Poetry bootstrap)
Config:      CA-009 → CA-014
CLI:         CA-015 → CA-022
Tools:       CA-023 → CA-032  (parallel after CA-023)
Security:    CA-033 → CA-040  (needs tools)
Memory:      CA-041 → CA-048  (checkpointer + session; CA-047 after CA-083)
RAG:         CA-049 → CA-062
Skills:      CA-063 → CA-072
MCP:         CA-073 → CA-082
Agents:      CA-083 → CA-098  (create_agent + init_chat_model only)
UI:          CA-099 → CA-108  (parallel with agents after CA-019)
Observability: CA-109 → CA-116
Projects:    CA-117 → CA-130  (needs agents)
Ship:        CA-131 → CA-150  (Poetry build/publish)
```

**Cross-epic note:** Implement **CA-047** (SummarizationMiddleware) immediately after **CA-083**, before CA-092+.

---

## Suggested MVP milestones

| Milestone | Stories | User-visible capability |
|-----------|---------|-------------------------|
| **M0: Skeleton** | CA-001 – CA-022 | `educode --help` works |
| **M1: Tools** | CA-023 – CA-040 | Safe file read/write + sandbox |
| **M2: Memory** | CA-041 – CA-048 | `thread_id` + checkpointer resume works |
| **M3: RAG** | CA-049 – CA-062 | `educode init` indexes codebase |
| **M4: Agents** | CA-063 – CA-098 | `educode run "fix bug"` via `create_agent` E2E |
| **M5: Polish** | CA-099 – CA-116 | Streaming UI, cost, tracing |
| **M6: Projects** | CA-117 – CA-130 | Multi-story autonomous projects |
| **M7: Ship** | CA-131 – CA-150 | Poetry build, PyPI-ready, CI green, docs |

---

## Story status board (template)

Copy into your tracker or mark inline as you progress:

| ID | Status | Assignee | Commit SHA |
|----|--------|----------|------------|
| CA-001 | backlog | | |
| CA-002 | backlog | | |
| … | | | |

---

*Generated from `CodingAgent_Architecture.html` — updated for Poetry + LangChain v1 (`create_agent`, `init_chat_model`).*
