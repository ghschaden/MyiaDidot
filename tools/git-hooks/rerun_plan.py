"""The pre-commit hook's shortcut for a commit that only accepts baselines
(TODO.md, T11): when the staged tree differs from one already checked only
under tests/data/, run what that can change instead of the whole suite.

    rerun_plan.py record STATE KEY TREE HEAD TOOLCHAIN REPRO OUTCOME
        after a run: STATE/KEY.meta, with the tests that failed (read from
        STATE/KEY.log's FAILED/ERROR lines) when OUTCOME is "fail"
    rerun_plan.py plan STATE TREE HEAD TOOLCHAIN REPRO
        before a run: prints the path of a file listing the pytest
        selection, or nothing (run everything)

A run is reused only with the same HEAD, toolchain and reproduce flag. The
selection is the earlier run's failed tests and every test module that
names a changed data file (its name without the style, as style_data()
builds it). A data file no test module names gives no plan: the full
suite runs. A run whose failure was not a test (reproduce, a crash) or
that was stopped records nothing.

A changed test module (tests/test_*.py, T11b) joins the selection itself:
it changes neither the fonts nor another module's outcome. One that
another module imports (test_composites's read_list), conftest.py, any
other helper under tests/ and anything outside tests/ give no plan. A
deleted module drops its earlier failures.
"""

import ast
import json
import re
import subprocess
import sys
from pathlib import Path

STYLES = ("BoldItalic", "Regular", "Italic", "Bold")
MODULE = re.compile(r"tests/test_[^/]*\.py$")
ONLY_CORE_FILES = ("scripts/only.py", "scripts/only_run.py")
GENERATOR_MAIN_FILES = ("scripts/make_bold.py", "scripts/make_italic.py")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def failed_tests(log):
    """The node ids pytest's summary names as FAILED or ERROR."""
    found = []
    for line in log.splitlines():
        m = re.match(r"(?:FAILED|ERROR) (\S+)", line)
        if m and m.group(1) not in found:
            found.append(m.group(1))
    return found


def record(state, key, tree, head, toolchain, repro, outcome):
    state = Path(state)
    log = (state / f"{key}.log").read_text(errors="replace") if (state / f"{key}.log").exists() else ""
    if outcome == "pass":
        failed = []
    else:
        failed = failed_tests(log)
        # a failure that is not a test's (make reproduce, a crash): not reusable
        if not failed or "a generator run would change" in log or "fontforge missing" in log:
            return
    (state / f"{key}.meta").write_text(json.dumps(
        {"tree": tree, "head": head, "toolchain": toolchain, "repro": repro, "failed": failed}))


def stem(path):
    """quality-Italic.txt -> quality.txt; the name a test module asks for"""
    name = Path(path).name
    base, dot, ext = name.partition(".")
    for s in STYLES:
        if base.endswith("-" + s):
            return base[: -len(s) - 1] + dot + ext
    return name


def plan(state, tree, head, toolchain, repro):
    state = Path(state)
    metas = sorted(state.glob("*.meta"), key=lambda p: p.stat().st_mtime, reverse=True)
    for meta in metas:
        try:
            m = json.loads(meta.read_text())
        except (OSError, ValueError):
            continue
        if (m.get("head"), m.get("toolchain"), m.get("repro")) != (head, toolchain, repro):
            continue
        if m["tree"] == tree:
            continue
        changed = git("diff-tree", "-r", "--name-only", m["tree"], tree).split()
        data = [p for p in changed if p.startswith("tests/data/")]
        changed_modules = [p for p in changed if p not in data]
        if not changed or not all(MODULE.match(p) for p in changed_modules):
            continue
        modules = git("ls-tree", "--name-only", tree, "tests/").split()
        modules = [p for p in modules if MODULE.match(p)]
        texts = {p: git("show", f"{tree}:{p}") for p in modules}
        selection = set()
        for path in changed_modules:
            name = Path(path).stem
            # an import line, or its path in quotes (a spec_from_file_location);
            # a docstring naming it is no import
            imported = re.compile(rf"^\s*(?:from|import)\s+{name}\b|['\"/]{name}(?:\.py)?['\"]", re.M)
            if any(imported.search(text) for p, text in texts.items() if p != path):
                # (a deleted one too: its importers still name it)
                return None  # a module others import: everything
            if path in texts:
                selection.add(path)
        for path in data:
            names = {stem(path), Path(path).name}
            users = {p for p, text in texts.items() if any(n in text for n in names)}
            if not users:
                return None  # a data file no module names: everything
            selection |= users
        for node in m["failed"]:
            module = node.split("::")[0]
            if module not in selection and module in texts:
                selection.add(node)
        if not selection:
            continue
        out = state / f"{tree}.select"
        out.write_text("\n".join(sorted(selection)) + "\n")
        return out
    return None


def _git_show_optional(rev, path):
    r = subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, text=True, check=False)
    return r.stdout if r.returncode == 0 else None


def _strip_docstrings(node):
    for n in ast.walk(node):
        if (isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
                and n.body and isinstance(n.body[0], ast.Expr)
                and isinstance(n.body[0].value, ast.Constant)
                and isinstance(n.body[0].value.value, str)):
            n.body = n.body[1:]
    return node


def _ast_dump(text, func_name=None):
    if text is None:
        return None
    tree = _strip_docstrings(ast.parse(text))
    if func_name is not None:
        funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == func_name]
        return [ast.dump(f) for f in funcs]
    return ast.dump(tree)


def only_singles_needed(head, tree):
    """True when `tree` vs `head` changes only.py, only_run.py, or def main()
    in make_bold.py / make_italic.py (comments and docstrings ignored;
    SyntaxError fails safe to True)."""
    changed = set(git("diff-tree", "-r", "--name-only", head, tree).split())
    for path in ONLY_CORE_FILES:
        if path in changed:
            try:
                if _ast_dump(_git_show_optional(head, path)) != _ast_dump(_git_show_optional(tree, path)):
                    return True
            except SyntaxError:
                return True
    for path in GENERATOR_MAIN_FILES:
        if path in changed:
            try:
                if _ast_dump(_git_show_optional(head, path), "main") != _ast_dump(_git_show_optional(tree, path), "main"):
                    return True
            except SyntaxError:
                return True
    return False


def main():
    cmd, *args = sys.argv[1:]
    if cmd == "record":
        record(*args)
    elif cmd == "plan":
        out = plan(*args)
        if out:
            print(Path(out).resolve())
    elif cmd == "only-singles":
        if only_singles_needed(*args):
            print("1")
    else:
        sys.exit(f"unknown command {cmd}")


if __name__ == "__main__":
    main()
