"""Generate the Human README logo lockups and GitHub social preview."""
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)

FONT_BLACK = r"C:\Windows\Fonts\ariblk.ttf"
FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_MONO = r"C:\Windows\Fonts\consolab.ttf"
FONT_UI = r"C:\Windows\Fonts\segoeuib.ttf"

# 10 x 9 pixel speech bubble. "#" = green pixel, "." = cutout/background.
MARK = [
    "..######..",
    ".########.",
    "##########",
    "##......##",
    "##.####.##",
    "##......##",
    "##.##...##",
    ".########.",
    "..###.....",
    "...##.....",
]

def font(path, size):
    candidates = [
        path,
        r"C:\Windows\Fonts\arialbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                continue
    return ImageFont.load_default()

def draw_tracked(draw, x, y, text, fnt, fill, tracking=0):
    cx = x
    for ch in text:
        draw.text((cx, y), ch, font=fnt, fill=fill)
        cx += draw.textlength(ch, font=fnt) + tracking
    return cx

def tracked_width(draw, text, fnt, tracking=0):
    return sum(draw.textlength(ch, font=fnt) + tracking for ch in text) - (tracking if text else 0)

def draw_mark(draw, x, y, cell, main, shadow, cutout, offset=None):
    offset = max(2, int(cell * 0.75)) if offset is None else offset
    for dx, dy, color in [(offset, offset, shadow), (0, 0, main)]:
        for row, line in enumerate(MARK):
            for col, bit in enumerate(line):
                if bit == "#":
                    x1 = x + dx + col * cell
                    y1 = y + dy + row * cell
                    draw.rectangle([x1, y1, x1 + cell - 1, y1 + cell - 1], fill=color)
    # cutouts are drawn over the main shape (not the shadow)
    for row, line in enumerate(MARK):
        for col, bit in enumerate(line):
            if bit == ".":
                x1 = x + col * cell
                y1 = y + row * cell
                draw.rectangle([x1, y1, x1 + cell - 1, y1 + cell - 1], fill=cutout)

def make_horizontal(bg, main, tagline, shadow, dark=False):
    W, H = 1200, 360
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    f_main = font(FONT_BLACK, 82)
    f_tag = font(FONT_MONO, 23)
    main_text = "Human README"
    tag_text = "WRITTEN BY HUMANS"
    cell = 14
    mark_w = 10 * cell
    mark_h = 9 * cell
    gap = 44
    text_w = d.textlength(main_text, font=f_main)
    total_w = mark_w + gap + text_w
    x0 = (W - total_w) // 2
    icon_x = x0
    icon_y = (H - mark_h - 10) // 2
    draw_mark(d, icon_x, icon_y, cell, main, shadow, bg)
    text_x = icon_x + mark_w + gap
    # vertically place main text and tagline together
    bbox = d.textbbox((0, 0), main_text, font=f_main)
    main_h = bbox[3] - bbox[1]
    block_h = main_h + 24 + 26
    main_y = (H - block_h) // 2 - bbox[1]
    d.text((text_x, main_y), main_text, font=f_main, fill=main)
    tag_y = main_y + bbox[1] + main_h + 24
    draw_tracked(d, text_x + 4, tag_y, tag_text, f_tag, tagline, tracking=5)
    return img

def make_mark():
    S = 512
    bg = "#0B3A21"; main = "#22C55E"; shadow = "#052E16"
    img = Image.new("RGB", (S, S), bg)
    d = ImageDraw.Draw(img)
    cell = 34
    mark_w, mark_h = 10 * cell, 9 * cell
    x = (S - mark_w - 14) // 2
    y = (S - mark_h - 14) // 2
    draw_mark(d, x, y, cell, main, shadow, bg)
    return img

def rounded_pill(d, x, y, text, fnt, text_color, bg, outline, pad_x=18, pad_y=10):
    tw = d.textlength(text, font=fnt)
    bbox = d.textbbox((0, 0), text, font=fnt)
    th = bbox[3] - bbox[1]
    w = int(tw + pad_x * 2)
    h = int(th + pad_y * 2 + 4)
    d.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=bg, outline=outline, width=2)
    d.text((x + pad_x, y + pad_y - bbox[1] + 1), text, font=fnt, fill=text_color)
    return w

def make_social():
    W, H = 1280, 640
    bg = "#07140D"
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    # subtle grid
    for gx in range(0, W, 48):
        d.line([(gx, 0), (gx, H)], fill="#0C2016", width=1)
    for gy in range(0, H, 48):
        d.line([(0, gy), (W, gy)], fill="#0C2016", width=1)
    # header lockup
    draw_mark(d, 72, 54, 7, "#22C55E", "#0A3A22", bg, offset=5)
    f_brand = font(FONT_BLACK, 30)
    d.text((166, 62), "Human README", font=f_brand, fill="#F3F7F2")
    # top-right pill
    f_pill = font(FONT_MONO, 18)
    label = "MIT  ·  OPEN SOURCE"
    pw = int(d.textlength(label, font=f_pill) + 40)
    d.rounded_rectangle([W - 72 - pw, 58, W - 72, 98], radius=12, fill="#0B2417", outline="#1F5A39", width=2)
    d.text((W - 72 - pw + 20, 68), label, font=f_pill, fill="#86EFAC")
    # headline
    f_h = font(FONT_BLACK, 76)
    d.text((76, 174), "READMEs that sound", font=f_h, fill="#F3F7F2")
    d.text((76, 262), "like a human.", font=f_h, fill="#4ADE80")
    f_sub = font(FONT_UI, 26)
    d.text((82, 374), "What 5,000 top-starred GitHub repositories actually do.", font=f_sub, fill="#A7B8AD")
    # pills
    f_chip = font(FONT_UI, 18)
    x = 82
    for text in ["Templates + guide", "5,000 repos analyzed", "3,871 qualifying", "264 blind reviews"]:
        x += rounded_pill(d, x, 430, text, f_chip, "#D1FAE5", "#0B2116", "#1E4D33") + 14
    # divider
    d.line([(80, 510), (W - 80, 510)], fill="#163826", width=2)
    # stats row
    stats = [
        ("976", "median README words"),
        ("7.28", "score with install command"),
        ("66.2%", "long READMEs missing a TOC"),
        ("0.068", "stars vs quality correlation"),
    ]
    f_num = font(FONT_BLACK, 34)
    f_lab = font(FONT_UI, 16)
    col_w = (W - 160) // 4
    for i, (num, lab) in enumerate(stats):
        sx = 80 + i * col_w
        d.text((sx, 540), num, font=f_num, fill="#F3F7F2")
        d.text((sx, 586), lab, font=f_lab, fill="#8FA597")
    return img

def build():
    light = make_horizontal("#F5F7F2", "#16A34A", "#14532D", "#0B3D20")
    dark = make_horizontal("#0B1F14", "#4ADE80", "#A7F3D0", "#064E3B", dark=True)
    mark = make_mark()
    social = make_social()
    light.save(ASSETS / "logo-light.png")
    dark.save(ASSETS / "logo-dark.png")
    light.save(ASSETS / "logo.png")
    mark.save(ASSETS / "logo-mark.png")
    social.save(ASSETS / "social-preview.png")
    print("wrote logo-light.png, logo-dark.png, logo.png, logo-mark.png, social-preview.png")

if __name__ == "__main__":
    build()
