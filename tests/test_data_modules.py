"""The generators' data modules hold data only (T5, docs/claude/tables.md):
each imports only other data modules, italic_geometry, hyphen_pairs, recipe_bands (the
bands that read their base, 2026-11-27: at import only the standard library,
held below) and the standard library, its functions read nothing but their own arguments and math,
and its generator re-exports every name, so GENERATOR.NAME still reads
the table.
"""

import ast
import builtins
import importlib
import sys

import pytest
from conftest import ROOT

DATA = sorted((ROOT / "scripts").glob("data_*.py"))
GENERATOR = {"data_regular": "derive", "data_italic": "make_italic",
             "data_bold": "make_bold", "data_bold_italic": "make_bold"}


def test_the_four_modules():
    assert sorted(p.stem for p in DATA) == sorted(GENERATOR)


@pytest.mark.parametrize("path", DATA, ids=lambda p: p.stem)
def test_imports_only_data(path):
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            mods = [node.module]
        else:
            continue
        for mod in mods:
            top = mod.split(".")[0]
            assert (top.startswith("data_") or top in ("italic_geometry", "recipe_bands", "hyphen_pairs")
                    or top in sys.stdlib_module_names), \
                f"{path.name}:{node.lineno} imports {mod}"


@pytest.mark.parametrize("path", DATA, ids=lambda p: p.stem)
def test_functions_read_only_their_arguments(path):
    tree = ast.parse(path.read_text())
    for fn in (n for n in tree.body if isinstance(n, ast.FunctionDef)):
        own = {a.arg for a in ast.walk(fn.args) if isinstance(a, ast.arg)}
        own |= {x.id for x in ast.walk(fn) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)}
        read = {x.id for x in ast.walk(fn) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load)}
        outside = read - own - {"math"} - set(dir(builtins))
        assert not outside, f"{path.name}: {fn.name} reads {sorted(outside)}"


@pytest.mark.parametrize("path", DATA, ids=lambda p: p.stem)
def test_generator_reexports(path):
    """Tables and constants (assignments) are re-exported on the generator so
    GENERATOR.NAME reads them; internal recipe helper functions (def) stay in
    the data module so adding one does not touch the generator or bust other
    styles' proofs."""
    data = importlib.import_module(path.stem)
    generator = importlib.import_module(GENERATOR[path.stem])
    tree = ast.parse(path.read_text())
    names = set()
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                names |= {x.id for x in ast.walk(target) if isinstance(x, ast.Name)}
    missing = sorted(n for n in names if getattr(generator, n, None) is not getattr(data, n))
    assert not missing, f"{GENERATOR[path.stem]} does not re-export {missing}"


def test_recipe_bands_imports_only_stdlib_at_top():
    """recipe_bands reaches derive only inside a band's call, so a data
    module that imports it still imports no generator"""
    tree = ast.parse((ROOT / "scripts" / "recipe_bands.py").read_text())
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            mods = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module]
            for mod in mods:
                assert mod.split(".")[0] in sys.stdlib_module_names, f"recipe_bands.py:{node.lineno} imports {mod}"
