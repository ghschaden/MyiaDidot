"""Install the accepted upright roman aleph in Bold.

The Bold Italic lower-return and upper-join coordinate repairs were retired
2026-12-12 once Bold Italic uni2135 was redrawn onto clean nodes from the
redrawn Italic uni2135 and marked drawn.
"""


def finish(font):
    """Apply the Bold upright aleph installation."""
    if "uni2135" not in font:
        return
    if font.info.styleName == "Bold":
        from upright_aleph import install

        install(font)
