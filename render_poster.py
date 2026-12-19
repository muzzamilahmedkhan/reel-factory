"""Render reel poster: template image + script text -> PNG (1080x1920).

Script format: lines of text; words wrapped in [brackets] render in gold.
A line containing only "</>" is replaced by a centered gold </> icon text.
"""
import os, sys, textwrap
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(BASE, "template.jpg")
FONTS = os.path.join(BASE, "fonts")
W, H = 1080, 1920

OFF_WHITE = (245, 240, 230)
GOLD = (232, 184, 75)
DIM = (180, 170, 155)

def load_font(size, bold=False):
    name = "JetBrainsMono-Bold.ttf" if bold else "JetBrainsMono-Regular.ttf"
    return ImageFont.truetype(os.path.join(FONTS, name), size)

def wrap_line(line, font, max_w, draw):
    words = line.split(" ")
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def draw_rich_line(draw, xy, parts, font, spacing=18):
    """parts: list of (text, is_gold). Returns end y."""
    x, y = xy
    for text, gold in parts:
        draw.text((x, y), text, font=font, fill=GOLD if gold else OFF_WHITE)
        x += draw.textlength(text, font=font) + spacing * 0.28
    return y

def render(script_path, out_path):
    img = Image.open(TEMPLATE).convert("RGB").resize((W, H), Image.LANCZOS)
    # darken top area slightly for text contrast
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for i in range(0, int(H * 0.45)):
        a = int(70 * (1 - i / (H * 0.45)))
        od.line([(0, i), (W, i)], fill=(0, 0, 0, a))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(img)

    max_w = int(W * 0.82)
    y = int(H * 0.10)
    body_size = 46
    font = load_font(body_size)
    small = load_font(34)

    # optional icon line "]]></>" style: if script has ICON first line
    lines = [l.rstrip("\n") for l in open(script_path, encoding="utf-8") if l.strip()]
    if lines and lines[0].strip() == "ICON":
        lines = lines[1:]
        icon_font = load_font(72, bold=True)
        tw = draw.textlength("</>", font=icon_font)
        draw.text(((W - tw) / 2, y), "</>", font=icon_font, fill=OFF_WHITE)
        y += 110
        # thin golden underline
        uw = int(tw * 0.9)
        draw.line([((W - uw) / 2, y), ((W + uw) / 2, y)], fill=GOLD, width=4)
        y += 60

    for raw in lines:
        raw = raw.strip()
        if not raw:
            y += 26
            continue
        is_small = raw.startswith("~")
        f = small if is_small else font
        # split into gold/normal segments on [brackets]
        segments, cur, gold = [], "", False
        i = 0
        while i < len(raw):
            c = raw[i]
            if c == "[":
                if cur:
                    segments.append((cur, gold)); cur = ""
                gold = True; i += 1
            elif c == "]" and gold:
                if cur:
                    segments.append((cur, gold)); cur = ""
                gold = False; i += 1
            else:
                cur += c; i += 1
        if cur:
            segments.append((cur, gold))
        plain = "".join(t for t, _ in segments)
        wrapped = wrap_line(plain, f, max_w, draw)
        for wl in wrapped:
            # re-tokenize wrapped line for gold segments: approximate by re-parsing raw proportionally is complex;
            # simpler: wrap each segment-aware - fall back: draw whole line checking gold via token positions
            parts = []
            rem = wl
            # rebuild gold map by walking segments
            seg_idx = 0
            # find segments intersecting this wrapped line: greedy match
            # Simpler robust approach: draw char-runs using original segment list matched by text search
            pos = 0
            # reconstruct: iterate segments, consume chars from rem
            tmp = wl
            # token approach: split wl into tokens and match against segments sequentially
            # Easiest correct: pre-wrap at segment level below. For now, draw with per-word gold lookup:
            words = wl.split(" ")
            # map each word to gold by scanning original segments
            # build flat char->gold map
            flat = []
            for t, g in segments:
                flat.extend([g] * len(t))
                flat.append(None)  # space boundary marker approx
            # fallback: draw words, determine gold by searching word in remaining segment stream
            # (kept simple: most reels use whole-line or few gold words)
            x = (W - draw.textlength(wl, font=f)) / 2
            # per-word draw with gold if the word (stripped of brackets) appeared inside []
            gold_words = set()
            import re
            gold_words = set(w.strip(".,!?;:()") for w in re.findall(r"\[([^\]]+)\]", raw))
            for word in words:
                key = word.strip(".,!?;:()")
                is_gold = key in gold_words and key != ""
                draw.text((x, y), word + " ", font=f, fill=GOLD if is_gold else OFF_WHITE)
                x += draw.textlength(word + " ", font=f)
            y += f.size + 18
        y += 8
    img.save(out_path, quality=95)
    print("Saved", out_path)

if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])
