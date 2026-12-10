# VeriPR

VeriPR is a repository-aware, multi-agent code review system for GitHub pull requests, built as a
final-year BS Computer Science project. Its idea is not to produce more AI comments but fewer comments
backed by evidence: every finding must quote the exact code it is about, plain Python checks that the
quoted code really exists in that file at those lines, and risky or uncertain findings are sent to a
human instead of being shown as fact.

Background and rules: [docs/CONTEXT.md](docs/CONTEXT.md). What is and is not built: [docs/SCOPE.md](docs/SCOPE.md).

## Backend setup (Windows, PowerShell)

Requires [uv](https://docs.astral.sh/uv/). uv provides Python 3.12 for the project, so the system
Python version does not matter.

All commands are run from the `backend` folder:

```powershell
cd D:\Projects\veripr\backend
```

### 1. Create the virtual environment (once)

```powershell
uv venv --python 3.12
```

This creates `backend\.venv`. Check the version:

```powershell
.\.venv\Scripts\python.exe --version     # should print Python 3.12.x
```

### 2. Install the packages (once, and again whenever requirements.txt changes)

```powershell
uv pip install -r requirements.txt
```

### 3. Activate the environment (in every new terminal)

```powershell
.\.venv\Scripts\Activate.ps1
```

The prompt then starts with `(backend)`. Type `deactivate` to leave it.

### 4. Run the server

```powershell
uvicorn app.main:app --reload --port 8000
```

Then open:

- http://localhost:8000/health returns `{"status":"ok"}`
- http://localhost:8000/docs is the interactive API documentation

Stop the server with `Ctrl+C`.

### 5. Run the tests and the linter

```powershell
pytest -v
ruff check .
```
