"""Windows cuts off nothing that is in use (scripts/set_win_metrics.py)."""

from set_win_metrics import reach, stacks


def test_text_stays_inside_the_clipping_limits(otf_path, ttfont):
    low, high = reach(otf_path)
    os2 = ttfont["OS/2"]
    assert high <= os2.usWinAscent + 0.5 and -low <= os2.usWinDescent + 0.5, (
        f"ink from {low:.0f} to {high:.0f}, limits -{os2.usWinDescent} and {os2.usWinAscent}: make winmetrics")


def test_the_stacks_are_there(shaper):
    texts = stacks(shaper.cmap)
    assert {"y\u0325", "\u0263\u0325", "l\u0304\u0301"} <= set(texts) and len(texts) > 3000
