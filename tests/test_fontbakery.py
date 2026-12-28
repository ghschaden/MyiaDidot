"""fontbakery's universal profile: no FAIL/ERROR/FATAL beyond the allowlist.

data/fontbakery-allow.txt lists "check-id  # reason" for known failures; a
listed check that passes again must be removed, so the list only shrinks.
A style can add its own (data/fontbakery-allow-Italic.txt), under the same rule.
"""

import json
import subprocess
from pathlib import Path

import pytest
import result_cache
from conftest import ROOT, style_data
from test_composites import read_list

BAD = {"FAIL", "ERROR", "FATAL"}


@pytest.fixture(scope="session")
def release_otf(ufo_path):
    from font_builds import compiled_variant

    return compiled_variant(ufo_path, "release_otf")


def fontbakery_failures(font_path, tmp_path):
    report = tmp_path / "fb.json"
    subprocess.run(
        [
            str(ROOT / ".venv/bin/fontbakery"), "check-universal",
            "-x", "fontdata_namecheck", "-x", "fontbakery_version",
            "--json", str(report), str(font_path),
        ],
        capture_output=True, text=True, check=False,
    )
    data = json.loads(report.read_text())
    failed = {}
    for section in data["sections"]:
        for check in section["checks"]:
            if check["result"] in BAD:
                msgs = [log["message"].get("message", "") for log in check.get("logs", []) if log.get("status") in BAD]
                check_id = check["key"][1].removeprefix("<FontBakeryCheck:").rstrip(">")
                failed[check_id] = msgs
    return failed


def test_fontbakery_universal(release_otf, tmp_path, ufo_path):
    allowed = read_list("fontbakery-allow.txt")
    extra = style_data("fontbakery-allow.txt", ufo_path)  # a style's own additions
    if extra.name != "fontbakery-allow.txt" and extra.exists():
        allowed = {**allowed, **read_list(extra.name)}
    failed = result_cache.value("fontbakery", result_cache.Code(()), [Path(__file__), release_otf],
                                lambda: fontbakery_failures(release_otf, tmp_path))
    new = {k: v for k, v in failed.items() if k not in allowed}
    stale = sorted(set(allowed) - set(failed))
    assert not new, "new fontbakery failures:\n" + "\n".join(
        f"  {k}: {' / '.join(str(m)[:300] for m in v)}" for k, v in new.items())
    assert not stale, f"fontbakery checks pass again, remove from the allowlist: {stale}"
