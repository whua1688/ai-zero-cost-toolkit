"""
sharkagent_sandbox — run UNTRUSTED, model-generated code safely.

Execution safety in the LLM Gauntlet is powered by the *SharkAgent* sandbox
approach, in two tiers:

  • This file = the OPEN, lightweight tier: static AST screening (deny dangerous
    imports / calls / dunder access) + an isolated subprocess (`python -I -S`) +
    a hard timeout. Enough to stop `os.system("rm -rf ...")` and infinite loops.

  • SharkAgent (product) = the PRODUCTION tier: OS-level dual-isolation (job
    objects, low-integrity tokens, network-egress control). Not bundled here.

A benchmark that runs whatever a model emits MUST sandbox it. This is that guard.
"""
from __future__ import annotations
import ast, os, subprocess, sys, tempfile

_DENY_MODULES = {
    "os", "sys", "subprocess", "shutil", "socket", "pathlib", "ctypes",
    "multiprocessing", "threading", "importlib", "builtins", "io", "requests",
    "urllib", "http", "pickle", "marshal", "glob", "resource", "signal", "atexit",
}
_DENY_CALLS = {"eval", "exec", "compile", "open", "__import__", "input",
               "exit", "quit", "help", "breakpoint", "globals", "locals", "vars"}


def static_screen(code: str):
    """Return (ok: bool, reason: str). Blocks dangerous imports/calls/dunders."""
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return False, f"SyntaxError: {e.msg} (line {e.lineno})"
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for n in node.names:
                if n.name.split(".")[0] in _DENY_MODULES:
                    return False, f"blocked import: {n.name}"
        elif isinstance(node, ast.ImportFrom):
            if (node.module or "").split(".")[0] in _DENY_MODULES:
                return False, f"blocked import: from {node.module}"
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in _DENY_CALLS:
                return False, f"blocked call: {node.func.id}()"
        elif isinstance(node, ast.Attribute):
            if isinstance(node.attr, str) and node.attr.startswith("__") and node.attr.endswith("__"):
                return False, f"blocked dunder access: .{node.attr}"
    return True, "ok"


def run(code: str, harness: str = "", timeout: int = 8):
    """Statically screen, then run code+harness in an isolated subprocess.
    Returns dict(ok, stdout, stderr, reason)."""
    ok, reason = static_screen(code + "\n" + harness)
    if not ok:
        return {"ok": False, "stdout": "", "stderr": "", "reason": reason}
    src = code + "\n\n" + harness
    fd, path = tempfile.mkstemp(suffix=".py")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(src)
        env = {"PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"}
        if os.name == "nt":  # Windows needs SystemRoot to start python
            env["SystemRoot"] = os.environ.get("SystemRoot", r"C:\Windows")
        try:
            p = subprocess.run([sys.executable, "-I", "-S", path],
                               capture_output=True, text=True, timeout=timeout, env=env)
        except subprocess.TimeoutExpired:
            return {"ok": False, "stdout": "", "stderr": "", "reason": f"timeout >{timeout}s (infinite loop?)"}
        if p.returncode != 0:
            err = (p.stderr or "").strip().splitlines()
            return {"ok": False, "stdout": p.stdout, "stderr": p.stderr,
                    "reason": (err[-1] if err else f"exit {p.returncode}")}
        return {"ok": True, "stdout": p.stdout, "stderr": p.stderr, "reason": "ok"}
    finally:
        try:
            os.unlink(path)
        except OSError:
            pass


if __name__ == "__main__":  # tiny self-test
    print(run("def f():\n    return 1+1", "print('OUT', f())"))           # ok
    print(run("import os\nos.system('echo hi')", "print(1)"))            # blocked
    print(run("while True:\n    pass", "", timeout=2))                   # timeout
