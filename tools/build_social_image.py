"""Build the social preview from the homepage character mark and bundled font.

Requires Pillow and fontTools. Run from the repository root:
    python tools/build_social_image.py
"""
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont


class MarkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inside = False
        self.mark = ""

    def handle_starttag(self, tag, attrs):
        if tag == "pre" and dict(attrs).get("id") == "mark":
            self.inside = True

    def handle_endtag(self, tag):
        if tag == "pre":
            self.inside = False

    def handle_data(self, data):
        if self.inside:
            self.mark += data


parser = MarkParser()
parser.feed(Path("index.html").read_text(encoding="utf-8"))
lines = parser.mark.splitlines()
if len(lines) != 18 or max(map(len, lines)) != 132:
    raise ValueError("Unexpected homepage mark dimensions")

font = TTFont("assets/fonts/fusion-pixel-12px-monospaced-zh_hans.otf.woff")
font.flavor = None
buffer = BytesIO()
font.save(buffer)
font_bytes = buffer.getvalue()

def face(size):
    return ImageFont.truetype(BytesIO(font_bytes), size)

image = Image.new("RGB", (1200, 630), "#000000")
draw = ImageDraw.Draw(image)
draw.fontmode = "1"
small = face(12)
large = face(24)

def centered(text, y, font):
    width = draw.textlength(text, font=font)
    if width > image.width - 80:
        raise ValueError("Text is too wide for the social card")
    draw.text(((image.width - width) / 2, y), text, font=font, fill="#ffffff")

centered("OPEN GAME OWNERSHIP PROTOCOL", 84, large)
mark_width = draw.textlength("M" * 132, font=small)
if mark_width > image.width - 80:
    raise ValueError("Character mark is too wide for the social card")
for index, line in enumerate(lines):
    draw.text(((image.width - mark_width) / 2, 175 + index * 12), line, font=small, fill="#ffffff")
centered("让玩家在数字时代真正拥有游戏", 458, large)
centered("LET PLAYERS TRULY OWN THEIR GAMES.", 510, large)
image.save("assets/ogop-social.png", optimize=True)
