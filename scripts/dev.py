import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
os.chdir(root)
env = dict(
    os.environ,
    PYTHONUTF8="1",
    PLAYWRIGHT_BROWSERS_PATH=str(root / ".venv" / "browsers"),
    PYTHONPATH=str(root),
    PLAYWRIGHT_NODEJS_PATH=shutil.which("node") or "node",
)
py = root / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
npm = shutil.which("npm.cmd" if os.name == "nt" else "npm") or "npm"


def run(*args, cwd=root):
    result = subprocess.run(args, check=False, cwd=cwd, env=env)
    if result.returncode:
        sys.exit(result.returncode)


def module(*args):
    run(py, "-m", *args)


def ui(*args):
    run(npm, *args, cwd=root / "frontend")


cmd = sys.argv[1]
if cmd == "setup":
    if not py.exists():
        run(sys.executable, "-m", "venv", ".venv")
    module("pip", "install", "-r", "requirements.lock")
    ui("ci")
    module("playwright", "install", "chromium", "--only-shell")
elif cmd in ("dev", "start", "e2e"):
    ui("run", "build")
    if cmd == "e2e":
        module("pytest", "-q", "tests/browser.py")
    else:
        env["ASL_DEV"] = "1" if cmd == "dev" else "0"
        module("backend.app.main")
elif cmd in ("migrate", "seed"):
    module("backend.app.db", cmd)
elif cmd == "eval":
    with tempfile.TemporaryDirectory(dir=root / ".venv") as tmp:
        env["ASL_DB_PATH"] = str(Path(tmp) / "eval.db")
        module("backend.app.services.evals", *sys.argv[2:])
elif cmd in ("check", "test"):
    with tempfile.TemporaryDirectory(dir=root / ".venv") as tmp:
        env["ASL_DB_PATH"] = str(Path(tmp) / "test.db")
        if cmd == "test":
            module("pytest", "-q", "tests")
        else:
            run(py, "scripts/check_spec.py")
            paths = ("backend", "tests", "scripts/dev.py")
            module("ruff", "check", *paths)
            module("ruff", "format", "--check", *paths)
            module(
                "mypy", "backend", "--check-untyped-defs", "--explicit-package-bases"
            )
            ui("exec", "--", "tsc", "--noEmit")
            ui("exec", "--", "prettier", "--check", "src")
            module("pytest", "-q", "tests/test_arch.py")
            module(
                "pytest",
                "--collect-only",
                "-q",
                *[str(p) for p in Path("tests").glob("test_*.py")],
                "tests/browser.py",
            )
else:
    sys.exit("setup | dev | start | migrate | seed | test | e2e | check | eval")
