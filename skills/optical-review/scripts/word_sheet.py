"""Words set in several fonts under each other, for judging spacing by eye.

    python skills/optical-review/scripts/word_sheet.py OUT.pdf SHEET.json

SHEET.json: {"title": "...", "fonts": {"now": "fonts/otf/X.otf", "A": "...", ...},
             "blocks": [{"title": "...", "rows": ["now", "A"], "text": "...",
                         "language": "el", "features": {"onum": true}}]}

Each row carries its font's name on a coloured tab; the words stay black, since
colour changes how white is judged. OUT.png gives one tall picture instead.
Rows never overlap; a text wider than the page is refused.
"""

import json
import sys
from pathlib import Path

import skia
import uharfbuzz as hb

WIDTH, HEIGHT, EDGE, TAB = 1190, 842, 40, 112
COLOURS = (0xFFB5482A, 0xFF3F7D3A, 0xFFD08A12, 0xFF8A2D52, 0xFF7A5A34)


class Setter:
    def __init__(self, path):
        self.face = hb.Face(hb.Blob.from_file_path(str(path)))
        self.font = hb.Font(self.face)
        self.type = skia.Typeface.MakeFromFile(str(path))

    def draw(self, canvas, text, x, y, size, language="en", features=None, colour=0xFF000000, limit=None):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        buf.language = language
        hb.shape(self.font, buf, features or {})
        k, ids, at = size / self.face.upem, [], []
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            ids.append(info.codepoint)
            at.append(skia.Point(x + pos.x_offset * k, y - pos.y_offset * k))
            x += pos.x_advance * k
        if limit and x > limit:
            raise SystemExit(f"too wide by {x - limit:.0f}: {text}")
        font = skia.Font(self.type, size)
        font.setSubpixel(True)
        font.setHinting(skia.FontHinting.kNone)
        run = skia.TextBlobBuilder()
        run.allocRunPos(font, ids, at)
        canvas.drawTextBlob(run.make(), 0, 0, skia.Paint(AntiAlias=True, Color=colour))


def pages(sheet):
    """Blocks shared out over pages, a block never cut."""
    size = sheet.get("size", 34)
    row, out, used = size * 1.42, [[]], EDGE + 46
    for block in sheet["blocks"]:
        need = 34 + row * len(block["rows"]) + 14
        if used + need > HEIGHT - EDGE and out[-1]:
            out.append([])
            used = EDGE + 46
        out[-1].append(block)
        used += need
    return out, size, row


def draw_page(canvas, sheet, blocks, fonts, size, row):
    label = fonts[next(iter(fonts))]
    colour = dict(zip(sheet["fonts"], COLOURS * 9))
    canvas.clear(skia.ColorWHITE)
    label.draw(canvas, sheet["title"], EDGE, EDGE + 14, 20, colour=0xFF6B2A12)
    y = EDGE + 46
    for block in blocks:
        label.draw(canvas, block["title"], EDGE, y + 12, 14, colour=0xFF5A4A2A)
        y += 34
        for name in block["rows"]:
            canvas.drawRect(skia.Rect.MakeXYWH(EDGE, y, TAB - 14, row - 6), skia.Paint(Color=colour[name]))
            label.draw(canvas, name, EDGE + 8, y + row * 0.56, 13, colour=0xFFFFFFFF)
            fonts[name].draw(canvas, block["text"], EDGE + TAB, y + row * 0.68, size, block.get("language", "en"),
                             block.get("features"), limit=WIDTH - EDGE)
            y += row
        y += 14


def main():
    out, sheet = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    fonts = {n: Setter(p) for n, p in sheet["fonts"].items()}
    shared, size, row = pages(sheet)
    if out.suffix == ".png":
        surface = skia.Surface(WIDTH, HEIGHT * len(shared))
        for i, blocks in enumerate(shared):
            part = skia.Surface(WIDTH, HEIGHT)
            draw_page(part.getCanvas(), sheet, blocks, fonts, size, row)
            surface.getCanvas().drawImage(part.makeImageSnapshot(), 0, HEIGHT * i)
        surface.makeImageSnapshot().save(str(out), skia.kPNG)
    else:
        stream = skia.FILEWStream(str(out))
        with skia.PDF.MakeDocument(stream) as document:
            for blocks in shared:
                with document.page(WIDTH, HEIGHT) as canvas:
                    draw_page(canvas, sheet, blocks, fonts, size, row)
    print(out, len(shared), "pages")


if __name__ == "__main__":
    main()
