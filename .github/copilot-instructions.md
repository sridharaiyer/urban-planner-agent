# GitHub Copilot Agent Instructions — uv Package Manager

## Rule: Always use `uv` for all Python operations

This project uses **`uv`** exclusively as its package manager and task runner.
All shell commands MUST use `uv` — never use `pip`, `poetry`, `pipenv`,
`hatch`, or `conda`.

---

## Installing dependencies

```bash
uv sync            # Install all dependencies from pyproject.toml / uv.lock
uv add <package>   # Add a new dependency
uv remove <pkg>    # Remove a dependency
```

---

## Activate the virtual environment

Before running any command, ensure `.venv` is activated in the current
terminal session — but only if it is not already active.

```bash
# Check and activate only if needed
if [[ -z "$VIRTUAL_ENV" ]]; then
  source .venv/bin/activate
fi
```

Always guard activation this way to avoid redundant sourcing.

---

## Running commands

Use `uv run` to execute any command within the project's virtual environment.
`uv run` automatically creates and manages `.venv/` — no manual activation needed.

```bash
uv run python src/main.py
uv run pytest tests/
uv run mypy .
uv run <any-cli-tool>
```

---

## Verify (when uncertain)

```bash
uv run which python   # Must point inside .venv/
uv run python --version
```

---

## Never do this

```bash
# ❌ Wrong — bypasses uv
pip install requests
python manage.py migrate
poetry add requests
source .venv/bin/activate && pytest

# ✅ Correct
uv add requests
uv run python manage.py migrate
uv run pytest
```

---

*This instruction file is enforced for all Copilot agent sessions in this
repository. Always use `uv` — no exceptions.*