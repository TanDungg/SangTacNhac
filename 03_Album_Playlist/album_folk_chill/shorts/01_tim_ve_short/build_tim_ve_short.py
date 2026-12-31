# -*- coding: utf-8 -*-
"""Build Short 1 — 'Tìm Về' (1080x1920 @ 30fps, bt709, -15.0 LUFS, 39.50s)
designed to drive viewers from YouTube Shorts (@dunglun1998) straight to the full
6-track Album 'Tìm Về Chốn Bình Yên' (https://youtu.be/_V-aFBYMcr4), and reusable on TikTok (@namm2306).

Features:
- Matching vertical 9:16 golden-hour Vietnamese countryside artwork + gentle Ken Burns loop
- Stacked glowing calligraphy header (SVN-Dancing Script + hairline gold divider + VNF Quicksand Bold, ZERO boxes)
- Fast sprite-stamped Mẫu 3: 40-column LED Dot-Matrix champagne-gold FFT + real gravity ice-white Peak-Hold
- Continuous 3-stage rolling conveyor-belt Anton karaoke lyrics (word-level timestamps from 01_tim_ve.json)
- Subtle floating golden firefly orbs + twinkling 4-point sparkles
- Clean bottom album CTA ('🎧 Nghe trọn Album 6 bài tại link bên dưới')
- Clean yuv420p + full bt709 color tags, AAC 256k 48kHz Stereo
"""
import json
import random
import subprocess
import time
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

SHORT_DIR = Path(__file__).resolve().parent
ALBUM_DIR = SHORT_DIR.parent.parent
FONTS_DIR = ALBUM_DIR / "_fonts"
LYRICS_JSON = ALBUM_DIR / "lyrics" / "01_tim_ve.json"

BG_IMG = SHORT_DIR / "bg_tim_ve_9x16.jpg"
AUDIO_WAV = SHORT_DIR / "Tim_Ve_Chorus_Short.wav"
CANVAS_JPG = SHORT_DIR / "_tmp_canvas_9x16.jpg"
TITLE_PNG = SHORT_DIR / "_tmp_title_rgba.png"
ASS_OUT = SHORT_DIR / "Tim_Ve_Short.ass"
SRT_OUT = SHORT_DIR / "Tim_Ve_Short.srt"
MP4_OUT = SHORT_DIR / "Tim_Ve_Short_1080x1920.mp4"
THUMB_OUT = SHORT_DIR / "Tim_Ve_Short_Thumbnail_1080x1920.jpg"
QA_GRID = SHORT_DIR / "_qa_tim_ve_short_preview.jpg"

W, H = 1080, 1920
FPS = 30
OFFSET = 58.40
DUR = 39.50

VIZ_W, VIZ_H = 780, 124
VIZ_X = (W - VIZ_W) // 2  # 150
VIZ_Y = 1336              # spans y=1336..1460


def fmt_ass(sec: float) -> str:
    cs = int(round(max(0.0, sec) * 100))
    h = cs // 360000
    cs %= 360000
    m = cs // 6000
    cs %= 6000
    s = cs // 100
    cs %= 100
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def fmt_srt(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h = ms // 3600000
    ms %= 3600000
    m = ms // 60000
    ms %= 60000
    s = ms // 1000
    ms %= 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def load_chorus_lines():
    """Read lines 08..15 from 01_tim_ve.json, splitting line 15 cleanly into 2 lines."""
    data = json.loads(LYRICS_JSON.read_text(encoding="utf-8"))
    raw_lines = data["lines"][8:16]  # 08..15 inclusive
    out = []
    for idx, ln in enumerate(raw_lines):
        words = ln["words"]
        if idx == len(raw_lines) - 1 and len(words) >= 9:
            # 'Nếu thương nhau tìm về bên nhau' + 'Nhé người...'
            w1 = words[:7]
            w2 = words[7:]
            out.append((True, [(w[0], float(w[1]), float(w[2])) for w in w1]))
            # Smooth linger for closing words
            last_end = max(float(w2[-1][2]), OFFSET + 38.80)
            w2_list = [(w2[0][0], float(w2[0][1]), float(w2[0][2]))]
            for k in range(1, len(w2) - 1):
                w2_list.append((w2[k][0], float(w2[k][1]), float(w2[k][2])))
            w2_list.append((w2[-1][0] + "...", float(w2[-1][1]), last_end))
            out.append((True, w2_list))
        else:
            is_hook = idx in (0, 2, 4, 6)
            out.append((is_hook, [(w[0], float(w[1]), float(w[2])) for w in words]))
    return out


def prepare_canvas(src: Path, dst: Path):
    im = Image.open(src).convert("RGB")
    tw, th = 1350, 2400
    src_r, dst_r = im.width / im.height, tw / th
    if src_r > dst_r:
        nw = int(im.height * dst_r)
        left = (im.width - nw) // 2
        im = im.crop((left, 0, left + nw, im.height))
    else:
        nh = int(im.width / dst_r)
        top = (im.height - nh) // 2
        im = im.crop((0, top, im.width, top + nh))
    im = im.resize((tw, th), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(1.07)
    im = im.convert("RGBA")

    # Soft top scrim (0..26%) so glowing header reads crisply
    top_scrim = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    td = ImageDraw.Draw(top_scrim)
    top_end = int(th * 0.26)
    for y in range(top_end):
        r = 1.0 - (y / top_end)
        td.line([(0, y), (tw, y)], fill=(12, 14, 24, int(92 * (r ** 1.45))))

    # Smooth bottom scrim (66%..100%) for LED visualizer + Anton lyrics + CTA
    bot_scrim = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bot_scrim)
    bot_start = int(th * 0.66)
    for y in range(bot_start, th):
        r = max(0.0, (y - bot_start) / (th - bot_start))
        bd.line([(0, y), (tw, y)], fill=(8, 10, 18, int(206 * (r ** 1.25))))

    out = Image.alpha_composite(Image.alpha_composite(im, top_scrim), bot_scrim).convert("RGB")
    out.save(dst, quality=95)


def draw_tracked_center(draw, text, y, font, fill, tracking=0, shadow=False):
    chars = list(text)
    ws = [draw.textbbox((0, 0), c, font=font)[2] - draw.textbbox((0, 0), c, font=font)[0] for c in chars]
    total_w = sum(ws) + tracking * (len(chars) - 1)
    px = (W - total_w) // 2
    for c, cw in zip(chars, ws):
        if shadow:
            draw.text((px + 2, y + 3), c, font=font, fill=(0, 0, 0, 155))
        draw.text((px, y), c, font=font, fill=fill)
        px += cw + tracking


def build_title_layer(out_png: Path | None = None) -> Image.Image:
    """Stacked glowing calligraphy header (ZERO boxes!):
    - 'Tìm Về' (SVN-Dancing Script, white + warm amber halo)
    - Gold hairline divider
    - 'DÂN GIAN ĐƯƠNG ĐẠI CHILL' (VNF Quicksand Bold, tracked)
    - 'NẤMM' (VNF Quicksand Bold, wide tracked)
    """
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    td = ImageDraw.Draw(txt)

    f_title = ImageFont.truetype(str(FONTS_DIR / "SVN-Dancing script.ttf"), 148)
    f_sub = ImageFont.truetype(str(FONTS_DIR / "vnf-quicksand-bold.ttf"), 27)
    f_artist = ImageFont.truetype(str(FONTS_DIR / "vnf-quicksand-bold.ttf"), 32)

    title_str = "Tìm Về"
    bb = td.textbbox((0, 0), title_str, font=f_title)
    tx = (W - (bb[2] - bb[0])) // 2
    ty = 136
    gd.text((tx, ty), title_str, font=f_title, fill=(255, 198, 96, 175))
    td.text((tx + 3, ty + 5), title_str, font=f_title, fill=(0, 0, 0, 155))
    td.text((tx, ty), title_str, font=f_title, fill=(255, 250, 240, 255))

    # Gold hairline divider
    div_y = 316
    gd.line([(W // 2 - 160, div_y), (W // 2 + 160, div_y)], fill=(255, 200, 96, 175), width=6)
    td.line([(W // 2 - 160, div_y), (W // 2 + 160, div_y)], fill=(255, 228, 156, 235), width=3)

    draw_tracked_center(gd, "DÂN GIAN ĐƯƠNG ĐẠI CHILL", 338, f_sub, (255, 206, 118, 130), tracking=4)
    draw_tracked_center(td, "DÂN GIAN ĐƯƠNG ĐẠI CHILL", 338, f_sub, (255, 236, 188, 245), tracking=4, shadow=True)

    draw_tracked_center(gd, "NẤMM", 386, f_artist, (255, 204, 108, 130), tracking=12)
    draw_tracked_center(td, "NẤMM", 386, f_artist, (255, 246, 222, 248), tracking=12, shadow=True)

    glow = glow.filter(ImageFilter.GaussianBlur(radius=12))
    out = Image.alpha_composite(glow, txt)
    if out_png is not None:
        out.save(out_png)
    return out


def build_led_sprites():
    sp_sz = 22
    hi = sp_sz * 4
    max_rows = 8
    dot_r = 16

    def make_dot(core_rgba, glow_rgba, blur_r=11):
        g = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        c = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        cd = ImageDraw.Draw(c)
        mid = hi // 2
        gd.ellipse([mid - dot_r - 12, mid - dot_r - 12, mid + dot_r + 12, mid + dot_r + 12], fill=glow_rgba)
        g = g.filter(ImageFilter.GaussianBlur(radius=blur_r))
        cd.ellipse([mid - dot_r, mid - dot_r, mid + dot_r, mid + dot_r], fill=core_rgba)
        merged = Image.alpha_composite(g, c).resize((sp_sz, sp_sz), Image.Resampling.LANCZOS)
        return np.asarray(merged, dtype=np.float32) / 255.0

    row_sprites = []
    for r in range(max_rows):
        frac = r / max_rows
        col = (255, int(214 + 36 * frac), int(112 + 128 * frac), int(218 + 34 * frac))
        glow_col = (255, 190, 74, int(95 + 75 * frac))
        row_sprites.append(make_dot(col, glow_col, blur_r=11))
    peak_sprite = make_dot((255, 255, 255, 252), (170, 224, 255, 175), blur_r=12)
    return row_sprites, peak_sprite


def compute_led_levels(wav_path: Path, dur: float, half_bars: int = 20):
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        nch = wf.getnchannels()
        raw = wf.readframes(wf.getnframes())
    pcm = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if nch > 1:
        pcm = pcm.reshape(-1, nch).mean(axis=1)

    total_frames = int(round(dur * FPS))
    n_fft = 2048
    window = np.hanning(n_fft).astype(np.float32)
    freqs = np.fft.rfftfreq(n_fft, d=1.0 / sr)
    edges = np.geomspace(52.0, 5600.0, half_bars + 1)
    band_bins = []
    for k in range(half_bars):
        idx = np.where((freqs >= edges[k]) & (freqs < edges[k + 1]))[0]
        if len(idx) == 0:
            idx = np.array([int(np.argmin(np.abs(freqs - edges[k])))])
        band_bins.append(idx)

    raw_levels = np.zeros((total_frames, half_bars), dtype=np.float32)
    for f in range(total_frames):
        center = int(round((f / FPS) * sr))
        st = center - n_fft // 2
        if st < 0:
            seg = np.pad(pcm[: max(0, st + n_fft)], (-st, 0))
        elif st + n_fft > len(pcm):
            seg = np.pad(pcm[st:], (0, st + n_fft - len(pcm)))
        else:
            seg = pcm[st : st + n_fft]
        if len(seg) < n_fft:
            seg = np.pad(seg, (0, n_fft - len(seg)))
        spec = np.abs(np.fft.rfft(seg * window))
        for k, idx in enumerate(band_bins):
            raw_levels[f, k] = np.sqrt(np.mean(spec[idx] ** 2)) * (1.0 + 0.036 * k)

    global_p98 = float(np.percentile(raw_levels, 98.5)) + 1e-6
    band_p98 = np.percentile(raw_levels, 98.0, axis=0) + 1e-6
    ref_scale = 0.55 * global_p98 + 0.45 * band_p98
    norm = np.power(np.clip(raw_levels / ref_scale, 0.0, 1.0), 0.76)

    taper = np.array([1.0 - 0.32 * ((k / (half_bars - 1)) ** 1.65) for k in range(half_bars)], dtype=np.float32)
    smoothed = np.zeros_like(norm)
    peaks = np.zeros_like(norm)
    envs = np.zeros(total_frames, dtype=np.float32)
    prev = np.zeros(half_bars, dtype=np.float32)
    peak_pos = np.zeros(half_bars, dtype=np.float32)
    peak_hold = np.zeros(half_bars, dtype=np.int32)
    peak_vel = np.zeros(half_bars, dtype=np.float32)

    for f in range(total_frames):
        target = norm[f] * taper
        spatial = 0.72 * target + 0.14 * np.roll(target, 1) + 0.14 * np.roll(target, -1)
        spatial[0] = 0.82 * target[0] + 0.18 * target[1]
        spatial[-1] = 0.82 * target[-1] + 0.18 * target[-2]
        cur = np.where(spatial > prev, prev + 0.68 * (spatial - prev), prev * 0.74 + 0.26 * spatial)
        t_sec = f / FPS
        env = 1.0
        if t_sec < 0.4:
            env = t_sec / 0.4
        elif t_sec > dur - 1.6:
            env = max(0.0, (dur - t_sec) / 1.6)
        cur_env = cur * env
        smoothed[f] = cur_env
        envs[f] = env
        prev = cur

        for k in range(half_bars):
            if cur_env[k] >= peak_pos[k]:
                peak_pos[k] = cur_env[k]
                peak_hold[k] = 7
                peak_vel[k] = 0.0
            else:
                if peak_hold[k] > 0:
                    peak_hold[k] -= 1
                else:
                    peak_vel[k] += 0.0085
                    peak_pos[k] = max(cur_env[k], peak_pos[k] - peak_vel[k])
        peaks[f] = peak_pos

    return smoothed, peaks, envs


def stamp_sprite(canvas: np.ndarray, sprite: np.ndarray, cx: int, cy: int, env: float):
    sh, sw, _ = sprite.shape
    x0, y0 = cx - sw // 2, cy - sh // 2
    x1, y1 = x0 + sw, y0 + sh
    sx0, sy0 = max(0, -x0), max(0, -y0)
    sx1, sy1 = sw - max(0, x1 - canvas.shape[1]), sh - max(0, y1 - canvas.shape[0])
    dx0, dy0 = max(0, x0), max(0, y0)
    dx1, dy1 = min(canvas.shape[1], x1), min(canvas.shape[0], y1)
    if dx1 <= dx0 or dy1 <= dy0:
        return
    src = sprite[sy0:sy1, sx0:sx1]
    dst = canvas[dy0:dy1, dx0:dx1]
    sa = src[:, :, 3:4] * env
    da = dst[:, :, 3:4]
    out_a = sa + da * (1.0 - sa)
    safe = np.where(out_a > 1e-5, out_a, 1.0)
    dst[:, :, :3] = (src[:, :, :3] * sa + dst[:, :, :3] * da * (1.0 - sa)) / safe
    dst[:, :, 3:4] = out_a


def render_led_frame(val_half, peak_half, env, row_sprites, peak_sprite):
    canvas = np.zeros((VIZ_H, VIZ_W, 4), dtype=np.float32)
    if env <= 0.02:
        return (canvas * 255).astype(np.uint8)
    bars = np.concatenate([val_half[::-1], val_half])
    p_bars = np.concatenate([peak_half[::-1], peak_half])
    col_step = 18
    x0 = (VIZ_W - (len(bars) - 1) * col_step) // 2
    base_y = VIZ_H - 16
    row_step = 12
    max_rows = 8

    for bi, (val, pval) in enumerate(zip(bars, p_bars)):
        cx = x0 + bi * col_step
        n_lit = min(max_rows, max(1, int(round(float(val) * max_rows)))) if env > 0.05 else 0
        for r in range(n_lit):
            stamp_sprite(canvas, row_sprites[r], cx, base_y - r * row_step, env)
        if env > 0.05:
            peak_row = min(float(max_rows) + 0.9, max(float(n_lit) + 0.55, float(pval) * max_rows + 0.92))
            stamp_sprite(canvas, peak_sprite, cx, int(round(base_y - peak_row * row_step)), env)
    return np.clip(canvas * 255.0, 0.0, 255.0).astype(np.uint8)


def build_ass_and_srt(lines):
    header = """[Script Info]
Title: Tìm Về - Nấmm (YouTube Shorts & TikTok 9:16)
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: LyricRoll,Anton,52,&H0076D8FF,&H00FFFDF8,&H180B0D18,&HA8000000,0,0,0,0,100,100,0.6,0,1,3.0,4.0,5,54,54,40,1
Style: AlbumCTA,VNF Quicksand,26,&H00A8E4FF,&H00FFFFFF,&H40080706,&H98000000,-1,0,0,0,100,100,0.8,0,1,1.6,2.2,5,40,40,40,1
Style: VectorFX,Arial,20,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    rng = random.Random(20261228)

    # 1. Floating warm golden firefly bokeh orbs
    orb_shape = "m 0 -8 b 4 -8 8 -4 8 0 b 8 4 4 8 0 8 b -4 8 -8 4 -8 0 b -8 -4 -4 -8 0 -8"
    for _ in range(26):
        t = rng.uniform(0.0, 3.5)
        while t < DUR - 0.6:
            life = rng.uniform(4.2, 7.2)
            en = min(DUR, t + life)
            x1 = rng.randint(50, 1030)
            y1 = rng.randint(240, 1780)
            x2 = max(30, min(1050, x1 + rng.randint(-75, 75)))
            y2 = max(60, min(1840, y1 + rng.randint(-190, -70)))
            sc = rng.randint(36, 104)
            fade_ms = int(min(1300, (en - t) * 400))
            col = rng.choice(["&H007CE4FF", "&H009CE8FF", "&H00FFE2C4"])
            events.append(
                f"Dialogue: 0,{fmt_ass(t)},{fmt_ass(en)},VectorFX,,0,0,0,,"
                f"{{\\an5\\move({x1},{y1},{x2},{y2})\\1c{col}\\3c&H805AAEFF&\\bord2.0\\blur4.8"
                f"\\alpha&H5E&\\fad({fade_ms},{fade_ms})\\fscx{sc}\\fscy{sc}"
                f"\\t(0,{int(life*500)},\\fscx{int(sc*1.32)}\\fscy{int(sc*1.32)})"
                f"\\t({int(life*500)},{int(life*1000)},\\fscx{int(sc*0.7)}\\fscy{int(sc*0.7)})"
                f"\\p1}}{orb_shape}{{\\p0}}"
            )
            t = en + rng.uniform(0.2, 1.8)

    # 2. Twinkling 4-point sparkles framing the title
    star_shape = "m 0 -14 b 2 -4 4 -2 14 0 b 4 2 2 4 0 14 b -2 4 -4 2 -14 0 b -4 -2 -2 -4 0 -14"
    for sx, sy, phase, max_sc in [(190, 178, 0.2, 82), (890, 184, 1.2, 86), (255, 424, 2.0, 62), (825, 420, 0.8, 64)]:
        t = phase
        while t < DUR - 0.6:
            en = min(DUR, t + 2.5)
            events.append(
                f"Dialogue: 2,{fmt_ass(t)},{fmt_ass(en)},VectorFX,,0,0,0,,"
                f"{{\\an5\\pos({sx},{sy})\\1c&H00D4F2FF&\\3c&H8078D2FF&\\bord1.4\\blur3.0"
                f"\\fad(750,850)\\fscx20\\fscy20"
                f"\\t(0,1150,\\fscx{max_sc}\\fscy{max_sc}\\frz35)"
                f"\\t(1150,2500,\\fscx18\\fscy18\\frz70)\\p1}}{star_shape}{{\\p0}}"
            )
            t += 3.6

    # 3. Continuous 3-stage rolling conveyor-belt Anton karaoke lyrics
    Y_EXIT   = 1482
    Y_ACTIVE = 1546
    Y_NEXT   = 1612
    Y_ENTER  = 1660
    WAIT_SCALE, EXIT_SCALE = 66, 84
    WAIT_ALPHA = "&H5C&"
    TRANS_MS, EXIT_SEC = 280, 0.34

    n = len(lines)
    starts = [round(max(0.0, words[0][1] - OFFSET), 2) for _, words in lines]
    ends = [starts[i + 1] if i + 1 < n else round(min(DUR - 0.4, words[-1][2] - OFFSET), 2) for i, (_, words) in enumerate(lines)]

    srt_entries = []
    for i, (is_hook, words) in enumerate(lines):
        st, en = starts[i], ends[i]
        plain_text = " ".join(w[0] for w in words)

        kf_parts = []
        for wi, (wtext, ws, we) in enumerate(words):
            rel_s = max(0.0, ws - OFFSET)
            rel_e = max(rel_s + 0.06, we - OFFSET)
            if wi + 1 < len(words):
                next_s = max(rel_e, words[wi + 1][1] - OFFSET)
                dur_cs = max(6, int(round((next_s - rel_s) * 100)))
            else:
                dur_cs = max(14, int(round((rel_e - rel_s) * 100)))
            sep = " " if wi < len(words) - 1 else ""
            kf_parts.append(f"{{\\kf{dur_cs}}}{wtext}{sep}")
        karaoke_str = "".join(kf_parts)

        active_scale = 104 if is_hook else 100
        gold_col = "&H0062D0FF&" if is_hook else "&H0076DCFF&"
        white_col = "&H00FFFDF8&"

        if i > 0:
            prev_st = starts[i - 1]
            s1 = (
                f"{{\\an5\\move(540,{Y_ENTER},540,{Y_NEXT},0,{TRANS_MS})"
                f"\\1c{white_col}\\fscx{WAIT_SCALE}\\fscy{WAIT_SCALE}"
                f"\\alpha&HFF&\\t(0,{TRANS_MS},0.65,\\alpha{WAIT_ALPHA})}}"
            )
            events.append(f"Dialogue: 3,{fmt_ass(prev_st)},{fmt_ass(st)},LyricRoll,,0,0,0,,{s1}{plain_text}")

        if i == 0:
            s2 = (
                f"{{\\an5\\move(540,{Y_ACTIVE + 30},540,{Y_ACTIVE},0,260)"
                f"\\1c{gold_col}\\2c{white_col}\\fscx92\\fscy92"
                f"\\t(0,260,0.65,\\fscx{active_scale}\\fscy{active_scale})"
                f"\\alpha&HAA&\\t(0,220,\\alpha&H00&)}}"
            )
        else:
            s2 = (
                f"{{\\an5\\move(540,{Y_NEXT},540,{Y_ACTIVE},0,{TRANS_MS})"
                f"\\1c{gold_col}\\2c{white_col}\\fscx{WAIT_SCALE}\\fscy{WAIT_SCALE}"
                f"\\t(0,{TRANS_MS},0.65,\\fscx{active_scale}\\fscy{active_scale})"
                f"\\alpha{WAIT_ALPHA}\\t(0,{int(TRANS_MS * 0.85)},\\alpha&H00&)}}"
            )
        events.append(f"Dialogue: 4,{fmt_ass(st)},{fmt_ass(en)},LyricRoll,,0,0,0,,{s2}{karaoke_str}")

        exit_end = min(DUR - 0.1, en + EXIT_SEC)
        exit_ms = max(120, int(round((exit_end - en) * 1000)))
        s3 = (
            f"{{\\an5\\move(540,{Y_ACTIVE},540,{Y_EXIT},0,{exit_ms})"
            f"\\1c{gold_col}\\fscx{active_scale}\\fscy{active_scale}\\alpha&H00&"
            f"\\t(0,{exit_ms},0.75,\\fscx{EXIT_SCALE}\\fscy{EXIT_SCALE}\\alpha&HFF&)}}"
        )
        events.append(f"Dialogue: 3,{fmt_ass(en)},{fmt_ass(exit_end)},LyricRoll,,0,0,0,,{s3}{plain_text}")
        srt_entries.append(f"{i + 1}\n{fmt_srt(st)} --> {fmt_srt(en)}\n{plain_text}\n")

    # 4. Clean Album CTA safely below rolling lyrics (no box!)
    events.append(
        f"Dialogue: 4,{fmt_ass(1.5)},{fmt_ass(38.2)},AlbumCTA,,0,0,0,,"
        f"{{\\an5\\pos(540,1704)\\fad(700,900)}}Nghe trọn Album 6 bài tại link bên dưới  ▼"
    )

    ASS_OUT.write_text(header + "\n".join(events) + "\n", encoding="utf-8-sig")
    SRT_OUT.write_text("\n".join(srt_entries), encoding="utf-8")
    print(f"Wrote {ASS_OUT.name} ({len(events)} events) and {SRT_OUT.name}")


def render_thumbnail(title_layer: Image.Image, row_sprites, peak_sprite):
    im = Image.open(CANVAS_JPG).convert("RGB").resize((W, H), Image.Resampling.LANCZOS).convert("RGBA")
    im.alpha_composite(title_layer)

    t_vals = np.linspace(0.0, 1.0, 20)
    demo_v = np.clip(0.88 * np.exp(-2.8 * (t_vals ** 1.4)) + 0.16 * np.sin(t_vals * 11.0 + 0.4), 0.12, 0.92)
    demo_p = np.clip(demo_v + 0.14, 0.25, 1.0)
    viz_rgba = render_led_frame(demo_v.astype(np.float32), demo_p.astype(np.float32), 0.96, row_sprites, peak_sprite)
    im.alpha_composite(Image.fromarray(viz_rgba, mode="RGBA"), dest=(VIZ_X, 1410))

    draw = ImageDraw.Draw(im)
    f_hook = ImageFont.truetype(str(FONTS_DIR / "Anton-Regular.ttf"), 50)
    f_cta = ImageFont.truetype(str(FONTS_DIR / "vnf-quicksand-bold.ttf"), 28)

    hook = "Ới ơi à gió đưa la đà..."
    bb = draw.textbbox((0, 0), hook, font=f_hook)
    hx = (W - (bb[2] - bb[0])) // 2
    draw.text((hx + 3, 1564), hook, font=f_hook, fill=(0, 0, 0, 185))
    draw.text((hx, 1560), hook, font=f_hook, fill=(255, 218, 120, 255), stroke_width=3, stroke_fill=(12, 14, 24, 230))

    draw_tracked_center(draw, "ALBUM 6 BÀI  •  TÌM VỀ CHỐN BÌNH YÊN", 1650, f_cta, (255, 244, 214, 238), tracking=2, shadow=True)
    im.convert("RGB").save(THUMB_OUT, quality=94)
    print(f"Saved thumbnail -> {THUMB_OUT.name}")


def render_video(row_sprites, peak_sprite):
    smoothed, peaks, envs = compute_led_levels(AUDIO_WAV, DUR, half_bars=20)
    total_frames = len(smoothed)

    # Gentle breathing Ken Burns motion on 1350x2400 canvas -> 1080x1920 @ 30fps
    frames_half = total_frames
    p = f"(0.5-0.5*cos(PI*on/{frames_half}))"
    fc = (
        f"[0:v]zoompan=z='1.0+0.07*{p}':x='(iw-iw/zoom)*(0.45+0.12*{p})':y='(ih-ih/zoom)*(0.48-0.06*{p})'"
        f":d={total_frames}:s={W}x{H}:fps={FPS}[bg];"
        f"[bg][2:v]overlay=0:0:shortest=0[bg_title];"
        f"[bg_title][3:v]overlay={VIZ_X}:{VIZ_Y}:shortest=1,"
        f"subtitles={ASS_OUT.name}:fontsdir=../../_fonts,"
        f"fade=t=in:st=0:d=0.6,fade=t=out:st={DUR-1.2:.2f}:d=1.2,format=yuv420p[vout]"
    )

    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-i", str(CANVAS_JPG),
        "-i", str(AUDIO_WAV),
        "-loop", "1", "-framerate", str(FPS), "-i", str(TITLE_PNG),
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{VIZ_W}x{VIZ_H}", "-r", str(FPS), "-i", "pipe:0",
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "1:a",
        "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-t", f"{DUR:.3f}",
        "-movflags", "+faststart",
        str(MP4_OUT),
    ]

    err_log = SHORT_DIR / "_tmp_ffmpeg.log"
    with open(err_log, "wb") as errf:
        proc = subprocess.Popen(cmd, cwd=str(SHORT_DIR), stdin=subprocess.PIPE, stderr=errf)
        for f in range(total_frames):
            frame = render_led_frame(smoothed[f], peaks[f], float(envs[f]), row_sprites, peak_sprite)
            try:
                proc.stdin.write(frame.tobytes())
            except BrokenPipeError:
                break
            if (f + 1) % 300 == 0 or f + 1 == total_frames:
                print(f"  Piped {f + 1}/{total_frames} visualizer frames...", flush=True)
        try:
            proc.stdin.close()
        except Exception:
            pass
        rc = proc.wait()
    if rc != 0:
        err_out = err_log.read_text(encoding="utf-8", errors="replace")
        print("FFMPEG ERROR:\n", err_out[-2500:], flush=True)
        raise RuntimeError(f"Short render failed (exit {rc})")
    err_log.unlink(missing_ok=True)


def make_qa_grid():
    tiles = []
    for t in (4, 14, 26, 36):
        jpg = SHORT_DIR / f"_tmp_qa_{t}.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(MP4_OUT), "-frames:v", "1", "-update", "1", str(jpg)],
            check=True,
        )
        tiles.append(Image.open(jpg).convert("RGB").resize((540, 960), Image.Resampling.LANCZOS))
        jpg.unlink(missing_ok=True)
    grid = Image.new("RGB", (540 * 2, 960 * 2), (10, 10, 14))
    for i, tile in enumerate(tiles):
        grid.paste(tile, ((i % 2) * 540, (i // 2) * 960))
    grid.save(QA_GRID, quality=92)
    print(f"Saved QA preview grid -> {QA_GRID.name}")


def main():
    t0 = time.time()
    prepare_canvas(BG_IMG, CANVAS_JPG)
    title_layer = build_title_layer(TITLE_PNG)
    row_sprites, peak_sprite = build_led_sprites()
    lines = load_chorus_lines()
    build_ass_and_srt(lines)
    render_thumbnail(title_layer, row_sprites, peak_sprite)
    render_video(row_sprites, peak_sprite)
    make_qa_grid()

    # Cleanup temp intermediates
    for tmp in (CANVAS_JPG, TITLE_PNG):
        tmp.unlink(missing_ok=True)
    mb = MP4_OUT.stat().st_size / (1024 * 1024)
    print(f"DONE! {MP4_OUT.name} ({mb:.2f} MB) in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
