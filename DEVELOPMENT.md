# Development & release testing

Copy-paste reference for testing **educode-agent** locally and after a PyPI release.

Repository: [github.com/3eyedtech-creator/educode-agent](https://github.com/3eyedtech-creator/educode-agent)

---

## Prerequisites

From the repo root:

```powershell
# Windows (PowerShell)
cd D:\my_projects\coding_agent
poetry install --with dev
```

```bash
# Linux / macOS
cd /path/to/educode-agent
poetry install --with dev
```

Set a throwaway project path for CLI smoke tests (any empty or sample repo):

```powershell
# Windows
$TEST_REPO = "D:\tmp\educode-test-project"
```

```bash
# Linux / macOS
export TEST_REPO=/tmp/educode-test-project
```

---

## 1. Test locally after every change

### Unit tests (run after each meaningful change)

```powershell
poetry run pytest tests/unit -v
```

```powershell
poetry run ruff check src tests
```

### Run CLI from source (always uses latest code)

```powershell
poetry run educode --version
poetry run educode --help
```

### Mock mode (no OpenAI API calls)

```powershell
# Windows — replace $TEST_REPO with your test project path
poetry run educode --repo $TEST_REPO init --mock-index
poetry run educode --repo $TEST_REPO --model mock:loop run "smoke test"
poetry run educode --repo $TEST_REPO --model mock:loop chat
```

```bash
# Linux / macOS
poetry run educode --repo "$TEST_REPO" init --mock-index
poetry run educode --repo "$TEST_REPO" --model mock:loop run "smoke test"
poetry run educode --repo "$TEST_REPO" --model mock:loop chat
```

### Real API smoke test (optional)

```powershell
# Windows
$env:OPENAI_API_KEY = "sk-your-key-here"
poetry run educode --repo $TEST_REPO init
poetry run educode --repo $TEST_REPO run "list files in this project"
```

```bash
# Linux / macOS
export OPENAI_API_KEY=sk-your-key-here
poetry run educode --repo "$TEST_REPO" init
poetry run educode --repo "$TEST_REPO" run "list files in this project"
```

### Use `educode` without `poetry run` (same venv)

```powershell
poetry shell
educode --version
educode --model mock:loop run "smoke test"
exit
```

### Simulate what PyPI users get (wheel install in fresh venv)

```powershell
# Windows
poetry build
python -m venv .venv-smoke
.\.venv-smoke\Scripts\Activate.ps1
pip install --upgrade pip
pip install dist\educode_agent-*.whl
educode --version
educode --repo $TEST_REPO init --mock-index
educode --repo $TEST_REPO --model mock:loop run "smoke test"
deactivate
```

```bash
# Linux / macOS
poetry build
python -m venv .venv-smoke
source .venv-smoke/bin/activate
pip install --upgrade pip
pip install dist/educode_agent-*.whl
educode --version
educode --repo "$TEST_REPO" init --mock-index
educode --repo "$TEST_REPO" --model mock:loop run "smoke test"
deactivate
```

> **Tip:** If you also have a global `educode` from pip/pipx, prefer `poetry run educode` during development so you do not run an old installed version by mistake.

---

## 2. Test after publishing to PyPI

Use a **clean environment** and a **separate test project** — not your dev checkout.

### Install / upgrade from PyPI

**Option A — fresh venv (recommended)**

```powershell
# Windows
python -m venv C:\tmp\educode-pypi-test
C:\tmp\educode-pypi-test\Scripts\Activate.ps1
pip install --upgrade pip
pip install --upgrade educode-agent
```

```bash
# Linux / macOS
python -m venv /tmp/educode-pypi-test
source /tmp/educode-pypi-test/bin/activate
pip install --upgrade pip
pip install --upgrade educode-agent
```

**Option B — pipx**

```powershell
pipx upgrade educode-agent
```

```powershell
# Or force reinstall
pipx install educode-agent --force
```

### Verify version

```powershell
pip show educode-agent
educode --version
```

Both should show the version you tagged (e.g. `0.1.1`). If stale, wait 1–2 minutes and run `pip install --upgrade educode-agent` again.

### End-user smoke test

```powershell
# Windows — mock (no API key)
mkdir $TEST_REPO -Force
cd $TEST_REPO
educode init --mock-index
educode --version
educode --model mock:loop run "smoke test"
educode --model mock:loop chat
```

```powershell
# Windows — real API
$env:OPENAI_API_KEY = "sk-your-key-here"
mkdir $TEST_REPO -Force
cd $TEST_REPO
educode init
educode run "list files in this project"
```

```bash
# Linux / macOS — mock
mkdir -p "$TEST_REPO"
cd "$TEST_REPO"
educode init --mock-index
educode --version
educode --model mock:loop run "smoke test"
```

```bash
# Linux / macOS — real API
export OPENAI_API_KEY=sk-your-key-here
mkdir -p "$TEST_REPO"
cd "$TEST_REPO"
educode init
educode run "list files in this project"
```

---

## 3. Release a new version to PyPI

### Bump version, tag, and publish

```powershell
# Bump (patch | minor | major)
poetry version patch

# Sync src/educode_agent/__init__.py to match pyproject.toml, then:
git add pyproject.toml src/educode_agent/__init__.py
git commit -m "chore(release): bump version to $(poetry version -s)"
git tag "v$(poetry version -s)"
git push origin master
git push origin "v$(poetry version -s)"
```

```bash
# Linux / macOS — same flow
poetry version patch
git add pyproject.toml src/educode_agent/__init__.py
git commit -m "chore(release): bump version to $(poetry version -s)"
git tag "v$(poetry version -s)"
git push origin master
git push origin "v$(poetry version -s)"
```

Pushing a `v*.*.*` tag triggers `.github/workflows/release.yml` (tests → build → PyPI → GitHub Release).

### Re-run a failed release on the same tag

```powershell
git tag -d v0.1.0
git push origin :refs/tags/v0.1.0
git tag v0.1.0
git push origin v0.1.0
```

Replace `v0.1.0` with your version.

---

## 4. Release checklist

```
[ ] poetry run pytest tests/unit -v
[ ] poetry run ruff check src tests
[ ] poetry run educode --model mock:loop run "smoke test"  (on $TEST_REPO)
[ ] poetry build + wheel smoke test in .venv-smoke
[ ] Bump version in pyproject.toml + src/educode_agent/__init__.py
[ ] git tag vX.Y.Z && git push origin master && git push origin vX.Y.Z
[ ] GitHub Actions "Release" workflow succeeded
[ ] Fresh venv: pip install --upgrade educode-agent
[ ] pip show + educode --version match new tag
[ ] educode init + run/chat in throwaway project
```

---

## 5. PyPI trusted publishing (one-time)

If GitHub Actions publish fails with `invalid-publisher`, configure PyPI to match the workflow exactly:

| Field | Value |
|-------|-------|
| Owner | `3eyedtech-creator` |
| Repository | `educode-agent` |
| Workflow | `release.yml` |
| Environment | `pypi` |

Also create GitHub environment **`pypi`**:  
[github.com/3eyedtech-creator/educode-agent/settings/environments](https://github.com/3eyedtech-creator/educode-agent/settings/environments)

For the first upload (project not on PyPI yet), add a **pending publisher** under PyPI account → Publishing.

---

## Quick reference

| Goal | Command |
|------|---------|
| Dev — latest source | `poetry run educode ...` |
| Dev — no API cost | `--model mock:loop` and/or `init --mock-index` |
| Dev — regression tests | `poetry run pytest tests/unit -v` |
| Pre-release sanity | `poetry build` → install wheel in fresh venv |
| Post-PyPI verify | fresh venv → `pip install --upgrade educode-agent` |
| Check installed version | `pip show educode-agent` and `educode --version` |
