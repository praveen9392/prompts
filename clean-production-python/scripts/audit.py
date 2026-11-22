#!/usr/bin/env python3
"""Fast AST audit for clean, production-safe Python.

Usage:
    python audit.py PATH [PATH ...] [--json] [--min-severity {nit,minor,major,blocker}]
                    [--max-args N] [--max-lines N] [--max-depth N]

Checks are deterministic and dependency-free (stdlib only). They complement ruff and mypy; they do
not replace them. Exit code is 1 when any BLOCKER or MAJOR finding remains, else 0.

Suppress a finding on its line with:  # noqa: RULE   or   # audit: ignore[RULE]
"""
from __future__ import annotations

import argparse
import ast
import io
import json
import re
import sys
import tokenize
from dataclasses import asdict, dataclass
from pathlib import Path

SEVERITY_ORDER = {"nit": 0, "minor": 1, "major": 2, "blocker": 3}
SKIP_DIRS = {".git", ".hg", ".venv", "venv", "env", "node_modules", "__pycache__", "build",
             "dist", ".tox", ".mypy_cache", ".ruff_cache", ".pytest_cache", "site-packages"}
LOG_METHODS = {"debug", "info", "warning", "warn", "error", "exception", "critical", "fatal", "log"}
LOGGER_NAMES = {"logger", "log", "logging", "_logger", "_log", "LOGGER", "LOG"}
REQUESTS_VERBS = {"get", "post", "put", "patch", "delete", "head", "options", "request"}
BLOCKING_IN_ASYNC = {("time", "sleep")}


@dataclass
class Finding:
    path: str
    line: int
    col: int
    rule: str
    severity: str
    message: str


class Auditor(ast.NodeVisitor):
    def __init__(self, path: str, source: str, max_args: int, max_lines: int, max_depth: int):
        self.path = path
        self.lines = source.splitlines()
        self.max_args, self.max_lines, self.max_depth = max_args, max_lines, max_depth
        self.findings: list[Finding] = []
        self.is_test = "test" in Path(path).name.lower() or "/tests/" in path.replace("\\", "/")
        self._handler_stack: list[ast.ExceptHandler] = []
        self._async_depth = 0

    # suppression handling and AST helpers
    def add(self, node: ast.AST, rule: str, severity: str, message: str) -> None:
        line = getattr(node, "lineno", 1)
        text = self.lines[line - 1] if 0 < line <= len(self.lines) else ""
        if "audit: ignore" in text and (rule in text or "audit: ignore]" in text):
            return
        if "noqa" in text:
            tail = text.split("noqa", 1)[1]
            if not tail.startswith(":") or rule in tail:
                return
        self.findings.append(
            Finding(self.path, line, getattr(node, "col_offset", 0), rule, severity, message)
        )

    @staticmethod
    def _is_swallow_body(body: list[ast.stmt]) -> bool:
        return all(
            isinstance(s, ast.Pass | ast.Continue)
            or (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant)
                and (s.value.value is Ellipsis or isinstance(s.value.value, str)))
            for s in body
        )

    @staticmethod
    def _name_of(node: ast.AST | None) -> str | None:
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            return node.attr
        return None

    def _calls_in(self, nodes: list[ast.stmt]):
        """Yield Call nodes in nodes without descending into nested function/class defs."""
        stack: list[ast.AST] = list(nodes)
        while stack:
            n = stack.pop()
            if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef | ast.Lambda):
                continue
            if isinstance(n, ast.Call):
                yield n
            stack.extend(ast.iter_child_nodes(n))

    # exception handling
    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        if node.type is None:
            self.add(node, "EX001", "blocker", "bare `except:` also catches KeyboardInterrupt/SystemExit; "
                     "catch a specific exception")
        else:
            names = {self._name_of(t) for t in (node.type.elts if isinstance(node.type, ast.Tuple)
                                                else [node.type])}
            broad = names & {"Exception", "BaseException"}
            if broad and self._is_swallow_body(node.body):
                self.add(node, "EX002", "blocker", f"`except {'/'.join(sorted(broad))}` silently swallowed "
                         "(RL-1): handle, translate, or log with traceback")
            elif "BaseException" in names:
                self.add(node, "EX006", "major", "catching BaseException also catches KeyboardInterrupt, "
                         "SystemExit and CancelledError; re-raise them or catch Exception")
            elif not broad and self._is_swallow_body(node.body):
                self.add(node, "EX007", "minor", "exception silently ignored; use contextlib.suppress(...) "
                         "with a comment if intentional")

        for sub in self._walk_no_defs(node.body):
            if isinstance(sub, ast.Raise) and sub.exc is not None and sub.cause is None:
                if isinstance(sub.exc, ast.Name) and node.name and sub.exc.id == node.name:
                    self.add(sub, "EX004", "minor", f"`raise {node.name}` resets context; use bare `raise`")
                elif not (isinstance(sub.exc, ast.Name) and sub.exc.id[:1].islower() and sub.exc.id != node.name):
                    self.add(sub, "EX003", "major", "raising a new exception inside `except` without `from`; "
                             "use `raise New(...) from exc` (or `from None` deliberately)")

        if node.name:
            for call in self._calls_in(node.body):
                if self._is_log_call(call) and self._func_attr(call) in {"error", "warning", "warn", "critical"}:
                    kw = {k.arg for k in call.keywords}
                    uses_exc = any(self._mentions_name(a, node.name) for a in call.args)
                    if uses_exc and "exc_info" not in kw:
                        self.add(call, "LG003", "major", "logging an exception's text drops the traceback; "
                                 "use `logger.exception(...)` or `exc_info=...`")
            logs = [c for c in self._calls_in(node.body) if self._is_log_call(c)]
            has_raise = any(isinstance(s, ast.Raise) for s in self._walk_no_defs(node.body))
            if logs and has_raise and any(self._func_attr(c) in {"error", "exception", "critical"} for c in logs):
                self.add(node, "EX005", "minor", "log-and-raise: log once at the boundary that handles the "
                         "error, not at every layer (EX-3)")

        self._handler_stack.append(node)
        self.generic_visit(node)
        self._handler_stack.pop()

    def _walk_no_defs(self, nodes: list[ast.stmt]):
        stack: list[ast.AST] = list(nodes)
        while stack:
            n = stack.pop()
            if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef | ast.Lambda):
                continue
            yield n
            stack.extend(ast.iter_child_nodes(n))

    def visit_Try(self, node: ast.Try) -> None:
        for sub in self._walk_no_defs(node.finalbody):
            if isinstance(sub, ast.Return | ast.Break | ast.Continue):
                self.add(sub, "EX008", "major", "return/break/continue in `finally` swallows in-flight "
                         "exceptions (EX-9)")
        self.generic_visit(node)

    visit_TryStar = visit_Try  # type: ignore[assignment]

    # calls: logging, print, datetime, subprocess, eval, requests, pickle, yaml
    def _func_attr(self, call: ast.Call) -> str | None:
        return call.func.attr if isinstance(call.func, ast.Attribute) else None

    def _is_log_call(self, call: ast.Call) -> bool:
        f = call.func
        if not (isinstance(f, ast.Attribute) and f.attr in LOG_METHODS):
            return False
        base = f.value
        name = base.id if isinstance(base, ast.Name) else (base.attr if isinstance(base, ast.Attribute) else "")
        return name in LOGGER_NAMES or name.lower().endswith("logger")

    @staticmethod
    def _mentions_name(node: ast.AST, name: str) -> bool:
        return any(isinstance(n, ast.Name) and n.id == name for n in ast.walk(node))

    def visit_Call(self, node: ast.Call) -> None:
        f = node.func
        # print()
        if isinstance(f, ast.Name) and f.id == "print" and not self.is_test:
            self.add(node, "LG001", "minor", "print() in application code; use a logger (RL-3)")
        # logging message formatting
        if self._is_log_call(node) and node.args:
            msg = node.args[1] if self._func_attr(node) == "log" and len(node.args) > 1 else node.args[0]
            if isinstance(msg, ast.JoinedStr):
                self.add(node, "LG002", "minor", "f-string in log message; use a stable event name with "
                         "structured fields or lazy %s args (LG-6)")
            elif (isinstance(msg, ast.BinOp) and isinstance(msg.op, ast.Mod | ast.Add)
                  and isinstance(msg.left, ast.Constant)) or (
                    isinstance(msg, ast.Call) and isinstance(msg.func, ast.Attribute)
                    and msg.func.attr == "format"):
                self.add(node, "LG002", "minor", "eager string formatting in log message (LG-6)")
        if isinstance(f, ast.Attribute):
            base = f.value.id if isinstance(f.value, ast.Name) else None
            # naive datetimes
            if f.attr == "utcnow":
                self.add(node, "PY002", "major", "datetime.utcnow() is naive and deprecated; use "
                         "datetime.now(UTC) (PY-7)")
            elif f.attr == "now" and not node.args and not node.keywords and (
                    base == "datetime" or (isinstance(f.value, ast.Attribute) and f.value.attr == "datetime")):
                self.add(node, "PY002", "major", "datetime.now() without tz is naive; use datetime.now(UTC) (PY-7)")
            # requests without timeout
            if base == "requests" and f.attr in REQUESTS_VERBS and not any(k.arg == "timeout" for k in node.keywords):
                self.add(node, "NET001", "blocker", "requests call without timeout can hang forever (RL-4)")
            if base == "requests" and self._async_depth:
                self.add(node, "ASYNC001", "blocker", "blocking `requests` call inside async def (RL-7)")
            # subprocess
            if base == "subprocess":
                for k in node.keywords:
                    if k.arg == "shell" and isinstance(k.value, ast.Constant) and k.value.value is True:
                        self.add(node, "SEC001", "blocker", "subprocess with shell=True; pass an argument list (RL-5)")
                if f.attr in {"run", "call", "check_call", "check_output"} and not any(
                        k.arg == "timeout" for k in node.keywords):
                    self.add(node, "NET002", "minor", "subprocess call without timeout (RL-4)")
            # pickle / marshal / yaml
            if base in {"pickle", "cPickle", "marshal", "dill"} and f.attr in {"load", "loads"}:
                self.add(node, "SEC003", "blocker", f"{base}.{f.attr} on untrusted data allows code execution (RL-5)")
            if base == "yaml" and f.attr == "load":
                loader = next((k.value for k in node.keywords if k.arg == "Loader"), None)
                if loader is None or "Safe" not in ast.dump(loader):
                    self.add(node, "SEC004", "blocker", "yaml.load without SafeLoader; use yaml.safe_load (RL-5)")
            # blocking sleep in async
            if (base, f.attr) in BLOCKING_IN_ASYNC and self._async_depth:
                self.add(node, "ASYNC001", "blocker", "time.sleep inside async def blocks the event loop; "
                         "use `await asyncio.sleep` (RL-7)")
            # verify=False
            for k in node.keywords:
                if k.arg == "verify" and isinstance(k.value, ast.Constant) and k.value.value is False:
                    self.add(node, "SEC005", "blocker", "TLS verification disabled (verify=False) (SC-9)")
        if isinstance(f, ast.Name) and f.id in {"eval", "exec"}:
            self.add(node, "SEC002", "blocker", f"{f.id}() is dangerous with non-constant input (RL-5)")
        if isinstance(f, ast.Name) and f.id == "input" and not self.is_test:
            pass  # interactive input is valid in CLIs; ruff/humans decide
        self.generic_visit(node)

    # functions: defaults, size, args, nesting
    def _check_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        a = node.args
        for default in [*a.defaults, *[d for d in a.kw_defaults if d is not None]]:
            mutable = isinstance(default, ast.List | ast.Dict | ast.Set) or (
                isinstance(default, ast.Call) and isinstance(default.func, ast.Name)
                and default.func.id in {"list", "dict", "set", "defaultdict", "deque"})
            if mutable:
                self.add(default, "PY001", "blocker", "mutable default argument is shared across calls; "
                         "use None and create inside (RL-6)")
        params = [p.arg for p in [*a.posonlyargs, *a.args, *a.kwonlyargs] if p.arg not in {"self", "cls"}]
        positional = [p.arg for p in [*a.posonlyargs, *a.args] if p.arg not in {"self", "cls"}]
        if len(positional) > self.max_args and not self.is_test:
            self.add(node, "FN003", "minor", f"{len(positional)} positional parameters (> {self.max_args}); "
                     "group into an object or make extras keyword-only (FN-3)")
        elif len(params) > self.max_args + 4 and not self.is_test:
            self.add(node, "FN003", "nit", f"{len(params)} parameters; consider a parameter object (FN-3)")
        length = (node.end_lineno or node.lineno) - node.lineno + 1
        if length > self.max_lines:
            self.add(node, "FN002", "minor", f"function `{node.name}` is {length} lines (> {self.max_lines}); "
                     "extract by level of abstraction (FN-1/FN-2)")
        depth = self._max_depth(node.body, 0)
        if depth > self.max_depth:
            self.add(node, "FN004", "minor", f"function `{node.name}` nests {depth} levels deep "
                     f"(> {self.max_depth}); use guard clauses/extraction (FN-7)")
        bool_flags = [p for p, d in zip(reversed(a.args), reversed(a.defaults), strict=False)
                      if isinstance(d, ast.Constant) and isinstance(d.value, bool)]
        if len(bool_flags) >= 2 and not self.is_test:
            self.add(node, "FN005", "nit", f"{len(bool_flags)} boolean flag parameters; likely multiple "
                     "behaviors in one function (FN-4)")

    def _max_depth(self, body: list[ast.stmt], level: int) -> int:
        best = level
        for stmt in body:
            if isinstance(stmt, ast.If | ast.For | ast.AsyncFor | ast.While | ast.Try | ast.With | ast.AsyncWith):
                children: list[list[ast.stmt]] = []
                if isinstance(stmt, ast.Try):
                    children = [stmt.body, *[h.body for h in stmt.handlers], stmt.orelse, stmt.finalbody]
                elif isinstance(stmt, ast.If):
                    children = [stmt.body, stmt.orelse]
                else:
                    children = [stmt.body, getattr(stmt, "orelse", [])]
                for child in children:
                    best = max(best, self._max_depth(child, level + 1))
        return best

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._check_function(node)
        saved, self._async_depth = self._async_depth, 0
        self.generic_visit(node)
        self._async_depth = saved

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._check_function(node)
        saved, self._async_depth = self._async_depth, 1
        self.generic_visit(node)
        self._async_depth = saved

    # remaining visitors: wildcard imports and assert
    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if any(a.name == "*" for a in node.names):
            self.add(node, "PY003", "minor", "wildcard import hides where names come from (PEP 8)")

    def visit_Assert(self, node: ast.Assert) -> None:
        if not self.is_test:
            self.add(node, "EX009", "nit", "assert is stripped under `python -O`; do not use it for runtime "
                     "validation (EX-12)")
        self.generic_visit(node)


BANNER_COMMENT = re.compile(r"^#+\s*[-=*#~_+/\\]{3,}|[-=*#~_+/\\]{4,}\s*$|^#{2,}")
LABEL_COMMENT = re.compile(r"^#\s*(utility|utilities|helpers?|helper functions?|misc|constants|imports)\s*(functions?|methods?)?\s*$",
                           re.IGNORECASE)


def audit_comments(path: str, source: str) -> list[Finding]:
    """Flag decorative and label-only comments (CM-7 to CM-9)."""
    findings: list[Finding] = []
    lines = source.splitlines()
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
    except (tokenize.TokenError, IndentationError):
        return findings
    for tok in tokens:
        if tok.type != tokenize.COMMENT:
            continue
        line_no, col = tok.start
        text = tok.string
        if line_no == 1 and text.startswith("#!"):
            continue
        raw = lines[line_no - 1] if 0 < line_no <= len(lines) else ""
        if "noqa" in raw or "audit: ignore" in raw:
            continue
        if BANNER_COMMENT.search(text):
            findings.append(Finding(path, line_no, col, "CM007", "minor",
                                    "decorative banner or divider comment; use a plain `# why` comment or "
                                    "split the file (CM-8)"))
        elif LABEL_COMMENT.match(text):
            findings.append(Finding(path, line_no, col, "CM009", "nit",
                                    "label-only comment adds no information; name things well or delete it (CM-9)"))
        elif len(text) > 1 and text[1] not in " !:" and not text.startswith("#!"):
            findings.append(Finding(path, line_no, col, "CM007", "nit",
                                    "put a space after `#` (CM-7)"))
    return findings


def iter_py_files(paths: list[str]):
    for raw in paths:
        p = Path(raw)
        if p.is_file() and p.suffix == ".py":
            yield p
        elif p.is_dir():
            for f in sorted(p.rglob("*.py")):
                if not any(part in SKIP_DIRS for part in f.parts):
                    yield f


def audit_file(path: Path, args: argparse.Namespace) -> list[Finding]:
    try:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(path))
    except SyntaxError as exc:
        return [Finding(str(path), exc.lineno or 1, exc.offset or 0, "SYN001", "blocker",
                        f"syntax error: {exc.msg}")]
    except (OSError, UnicodeDecodeError) as exc:
        return [Finding(str(path), 1, 0, "IO001", "minor", f"could not read file: {exc}")]
    auditor = Auditor(str(path), source, args.max_args, args.max_lines, args.max_depth)
    auditor.visit(tree)
    return auditor.findings + audit_comments(str(path), source)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="+", help="files or directories to audit")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    parser.add_argument("--min-severity", choices=list(SEVERITY_ORDER), default="minor")
    parser.add_argument("--max-args", type=int, default=5, help="max positional parameters (default 5)")
    parser.add_argument("--max-lines", type=int, default=60, help="max function length (default 60)")
    parser.add_argument("--max-depth", type=int, default=4, help="max nesting depth (default 4)")
    args = parser.parse_args(argv)

    findings: list[Finding] = []
    files = list(iter_py_files(args.paths))
    for f in files:
        findings.extend(audit_file(f, args))
    floor = SEVERITY_ORDER[args.min_severity]
    shown = sorted((f for f in findings if SEVERITY_ORDER[f.severity] >= floor),
                   key=lambda f: (-SEVERITY_ORDER[f.severity], f.path, f.line))

    if args.json:
        print(json.dumps([asdict(f) for f in shown], indent=2))
    else:
        for f in shown:
            print(f"{f.path}:{f.line}:{f.col + 1}: {f.severity.upper():7} {f.rule} {f.message}")
        counts = {s: sum(1 for f in shown if f.severity == s) for s in SEVERITY_ORDER}
        summary = ", ".join(f"{n} {s}" for s, n in sorted(counts.items(), key=lambda kv: -SEVERITY_ORDER[kv[0]]) if n)
        print(f"\nAudited {len(files)} file(s): {summary or 'no findings'}.", file=sys.stderr)
    return 1 if any(SEVERITY_ORDER[f.severity] >= SEVERITY_ORDER["major"] for f in shown) else 0


if __name__ == "__main__":
    raise SystemExit(main())
