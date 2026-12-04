"""The pre-commit hook's shortcut for commits that only accept baselines
(tools/git-hooks/rerun_plan.py, TODO.md T11), on a throwaway repository."""

import importlib.util
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("rerun_plan", ROOT / "tools/git-hooks/rerun_plan.py")
rerun_plan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rerun_plan)


def git(repo, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env |= {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.org",
            "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.org"}
    # a throwaway repository: never sign (the global signing program may not run here)
    return subprocess.run(["git", "-C", str(repo), "-c", "commit.gpgsign=false", *args],
                          capture_output=True, text=True,
                          check=True, env=env).stdout.strip()


def tree(repo, files):
    for path, text in files.items():
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        (repo / path).write_text(text)
    git(repo, "add", "-A")
    return git(repo, "write-tree")


def test_plan(tmp_path, monkeypatch):
    repo, state = tmp_path / "repo", tmp_path / "state"
    repo.mkdir()
    state.mkdir()
    git(repo, "init", "-q")
    base = tree(repo, {
        "tests/test_fake_quality.py": 'style_data("quality.txt", p)\n',
        "tests/test_other.py": "nothing\n",
        "tests/data/quality-Italic.txt": "a\n",
        "tests/data/unread.txt": "a\n",
        "scripts/x.py": "a\n",
    })
    git(repo, "commit", "-q", "-m", "base")
    head = git(repo, "rev-parse", "HEAD")
    monkeypatch.chdir(repo)
    (state / "k.log").write_text("FAILED tests/test_other.py::test_b[x] - no\n")
    rerun_plan.record(str(state), "k", base, head, "T", "1", "fail")
    assert json.loads((state / "k.meta").read_text())["failed"] == ["tests/test_other.py::test_b[x]"]

    only_data = tree(repo, {"tests/data/quality-Italic.txt": "b\n"})
    out = rerun_plan.plan(str(state), only_data, head, "T", "1")
    assert out.read_text().split() == ["tests/test_fake_quality.py", "tests/test_other.py::test_b[x]"]
    # another HEAD or toolchain: everything
    assert rerun_plan.plan(str(state), only_data, "0" * 40, "T", "1") is None
    assert rerun_plan.plan(str(state), only_data, head, "U", "1") is None
    # a script changed too: everything
    git(repo, "checkout", "-q", "--", ".")
    with_script = tree(repo, {"tests/data/quality-Italic.txt": "b\n", "scripts/x.py": "b\n"})
    assert rerun_plan.plan(str(state), with_script, head, "T", "1") is None
    # a data file no module names: everything
    unread = tree(repo, {"scripts/x.py": "a\n", "tests/data/unread.txt": "b\n"})
    assert rerun_plan.plan(str(state), unread, head, "T", "1") is None


def test_record_skips_failures_not_of_tests(tmp_path):
    (tmp_path / "k.log").write_text("pre-commit: a generator run would change the generated styles\n")
    rerun_plan.record(str(tmp_path), "k", "t", "h", "T", "1", "fail")
    assert not (tmp_path / "k.meta").exists()


def test_plan_test_modules(tmp_path, monkeypatch):
    """T11b: a commit that changes only test modules runs them and the
    earlier failures; a module another imports, a helper or a script runs
    everything."""
    repo, state = tmp_path / "repo", tmp_path / "state"
    repo.mkdir()
    state.mkdir()
    git(repo, "init", "-q")
    files = {
        "tests/conftest.py": "a\n",
        "tests/test_helper.py": "def read_list(): pass\n",
        "tests/test_user.py": "from test_helper import read_list\n",
        "tests/test_gate.py": "a\n",
        "tests/test_other.py": "a\n",
        "tests/test_gone.py": "a\n",
        "tests/data/quality-Italic.txt": "a\n",
        "tests/test_fake_quality.py": 'style_data("quality.txt", p)\n',
    }
    base = tree(repo, files)
    git(repo, "commit", "-q", "-m", "base")
    head = git(repo, "rev-parse", "HEAD")
    monkeypatch.chdir(repo)
    (state / "k.log").write_text("FAILED tests/test_gate.py::test_a[x] - no\n"
                                 "FAILED tests/test_other.py::test_b - no\n"
                                 "FAILED tests/test_gone.py::test_c - no\n")
    rerun_plan.record(str(state), "k", base, head, "T", "0", "fail")

    def plan_for(changes, removed=()):
        git(repo, "checkout", "-q", "--", ".")
        git(repo, "clean", "-qfd")
        for path in removed:
            (repo / path).unlink()
        return rerun_plan.plan(str(state), tree(repo, changes), head, "T", "0")

    # the gate's one-line fix: that module, the other failure
    out = plan_for({"tests/test_gate.py": "b\n"})
    assert out.read_text().split() == ["tests/test_gate.py", "tests/test_gone.py::test_c",
                                       "tests/test_other.py::test_b"]
    # a module and a baseline together; a new module; a deleted module
    out = plan_for({"tests/test_gate.py": "b\n", "tests/data/quality-Italic.txt": "b\n",
                    "tests/test_new.py": "a\n"}, removed=["tests/test_gone.py"])
    assert out.read_text().split() == ["tests/test_fake_quality.py", "tests/test_gate.py", "tests/test_new.py",
                                       "tests/test_other.py::test_b"]
    # a module another imports, conftest, a script: everything
    assert plan_for({"tests/test_helper.py": "def read_list(): return 1\n"}) is None
    assert plan_for({"tests/conftest.py": "b\n"}) is None
    assert plan_for({"tests/test_gate.py": "b\n", "scripts/x.py": "b\n"}) is None


def test_only_singles_needed(tmp_path, monkeypatch):
    """T13: tier 3 single-glyph --only tests run in pre-commit when only.py,
    only_run.py, or def main() of make_bold.py / make_italic.py changes
    (ignoring comments and docstrings; SyntaxError fails safe to True)."""
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    base_files = {
        "scripts/only.py": '"""doc"""\nROOTS = ["o"]\n',
        "scripts/only_run.py": "def begin():\n    return 1\n",
        "scripts/make_bold.py": 'JOBS = 8\ndef helper():\n    return 1\ndef main():\n    """doc"""\n    return helper()\n',
        "scripts/make_italic.py": "def main():\n    return 1\n",
        "scripts/other.py": "x = 1\n",
    }
    tree(repo, base_files)
    git(repo, "commit", "-q", "-m", "base")
    head = git(repo, "rev-parse", "HEAD")
    monkeypatch.chdir(repo)

    def needed_for(changes):
        git(repo, "checkout", "-q", "HEAD", "--", ".")
        return rerun_plan.only_singles_needed(head, tree(repo, changes))

    assert not needed_for({"scripts/other.py": "x = 2\n"})
    assert not needed_for({"scripts/only.py": '"""updated doc"""\n# comment\nROOTS = ["o"]\n'})
    assert needed_for({"scripts/only.py": '"""doc"""\nROOTS = ["o", "n"]\n'})
    assert needed_for({"scripts/only_run.py": "def begin():\n    return 2\n"})
    # module constant or helper change outside def main(): tier 2 suffices
    assert not needed_for({"scripts/make_bold.py": 'JOBS = 4\ndef helper():\n    return 2\ndef main():\n    """other"""\n    return helper()\n'})
    assert needed_for({"scripts/make_bold.py": 'JOBS = 8\ndef helper():\n    return 1\ndef main():\n    return helper() + 1\n'})
    assert needed_for({"scripts/make_italic.py": "def main():\n    return 2\n"})
    assert needed_for({"scripts/make_bold.py": "def main(:\n"})


def test_tree_key_ignores_docs_and_fontlog_content(tmp_path, monkeypatch):
    """Editing FONTLOG.txt, TODO.md, CLAUDE.md, or an existing docs/ file does
    not change tree_key; deleting FONTLOG.txt, adding/removing docs/ or proofs/
    paths, or changing test-relevant code/data does."""
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    base = tree(repo, {
        "sources/x.txt": "1\n",
        "scripts/a.py": "x = 1\n",
        "tests/test_a.py": "pass\n",
        "OFL.txt": "license\n",
        "FONTLOG.txt": "entry 1\n",
        "TODO.md": "todo 1\n",
        "docs/note.md": "v1\n",
        "proofs/p1.pdf": "pdf1\n",
    })
    monkeypatch.chdir(repo)
    base_key = rerun_plan.tree_key(base)

    # Non-test prose edits keep the exact same key
    prose = tree(repo, {"FONTLOG.txt": "entry 2\n", "TODO.md": "todo 2\n",
                        "CLAUDE.md": "notes\n", "docs/note.md": "v2\n"})
    assert rerun_plan.tree_key(prose) == base_key

    # Adding a proof PDF changes the key (test_accepted.py checks existence)
    added_pdf = tree(repo, {"proofs/p2.pdf": "pdf2\n"})
    assert rerun_plan.tree_key(added_pdf) != base_key

    # Deleting FONTLOG.txt changes the key (test_release.py reads it)
    (repo / "proofs/p2.pdf").unlink()
    (repo / "FONTLOG.txt").unlink()
    git(repo, "add", "-A")
    no_fontlog = git(repo, "write-tree")
    assert rerun_plan.tree_key(no_fontlog) != base_key

    # Changing a script changes the key
    (repo / "FONTLOG.txt").write_text("entry 1\n")
    changed_script = tree(repo, {"scripts/a.py": "x = 2\n"})
    assert rerun_plan.tree_key(changed_script) != base_key


def test_plan_ignores_non_test_files_and_routes_review_docs(tmp_path, monkeypatch):
    """Updating baselines alongside FONTLOG/TODO still uses selective rerun;
    adding/removing docs/ or proofs/ files selects tests/test_accepted.py;
    deleting FONTLOG.txt falls back to the full suite."""
    repo, state = tmp_path / "repo", tmp_path / "state"
    repo.mkdir()
    state.mkdir()
    git(repo, "init", "-q")
    base = tree(repo, {
        "tests/test_fake_quality.py": 'style_data("quality.txt", p)\n',
        "tests/test_accepted.py": "pass\n",
        "tests/data/quality-Italic.txt": "a\n",
        "FONTLOG.txt": "v1\n",
        "TODO.md": "v1\n",
        "proofs/p1.pdf": "pdf\n",
    })
    git(repo, "commit", "-q", "-m", "base")
    head = git(repo, "rev-parse", "HEAD")
    monkeypatch.chdir(repo)
    (state / "k.log").write_text("")
    rerun_plan.record(str(state), "k", base, head, "T", "1", "pass")

    # Baseline + FONTLOG + TODO: still selective (only quality module)
    with_docs = tree(repo, {"tests/data/quality-Italic.txt": "b\n",
                            "FONTLOG.txt": "v2\n", "TODO.md": "v2\n"})
    out = rerun_plan.plan(str(state), with_docs, head, "T", "1")
    assert out.read_text().split() == ["tests/test_fake_quality.py"]

    # Adding a review PDF after pass: runs only tests/test_accepted.py
    git(repo, "checkout", "-q", "HEAD", "--", ".")
    with_pdf = tree(repo, {"proofs/p2.pdf": "pdf2\n", "FONTLOG.txt": "v3\n"})
    out = rerun_plan.plan(str(state), with_pdf, head, "T", "1")
    assert out.read_text().split() == ["tests/test_accepted.py"]

    # Deleting FONTLOG.txt: full suite (None)
    git(repo, "checkout", "-q", "HEAD", "--", ".")
    git(repo, "clean", "-qfd")
    (repo / "FONTLOG.txt").unlink()
    git(repo, "add", "-A")
    assert rerun_plan.plan(str(state), git(repo, "write-tree"), head, "T", "1") is None
