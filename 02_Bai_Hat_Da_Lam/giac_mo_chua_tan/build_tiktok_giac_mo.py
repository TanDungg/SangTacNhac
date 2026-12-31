# -*- coding: utf-8 -*-
"""Build TikTok 9:16 (1080x1920 @ 30fps) Lyric Video + Matching Cover Thumbnail for
Bridge -> Explosive Final Chorus -> Soaring Title Post-Chorus -> Signature Synth Outro
(02:24.20 -> 03:26.20, 62.00s) of 'Giấc Mơ Chưa Tan' — Nấmm Music.

Matches the finalized Nấmm Music 9:16 visual design system:
- Stacked two-tone Gaussian-glow PNG title ('SVN-Dancing Script': 'Giấc Mơ' white +
  'Chưa Tan' champagne gold), glowing gold divider, airy tracked 'VNF Quicksand' Bold ('NẤMM').
- Zero boxes behind text.
- 'Anton' reserved exclusively for continuous 3-stage rolling conveyor-belt karaoke lyrics
  aligned word-by-word via faster-whisper.
- 40-column LED Dot-Matrix + Peak-Hold FFT equalizer (Mẫu 3) positioned cleanly on dark
  rain-wet overpass asphalt below the man's shoes.
- Bespoke 9:16 Makoto Shinkai twilight overpass artwork with smooth Ken Burns, drifting
  golden dream embers, bokeh orbs, and twinkling twilight stars.
"""
import json
import math
import random
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

PROJ = Path(__file__).resolve().parent
LOCAL_FONTS = PROJ / "_fonts"
FONT_SOURCES = [
    Path(r"C:\Windows\Fonts\SVN-Dancing script.ttf"),
    Path(r"C:\Windows\Fonts\vnf-quicksand-bold.ttf"),
    Path(r"D:\YouTube-Studio\Voxel-Studio\Goc-Pho-Ky-La\fonts\Anton-Regular.ttf"),
]

SRC_ART = Path(
    r"C:\Users\admin\.gemini\antigravity\brain\ee167c08-209f-401b-93ce-c73cd371da32"
    r"\giac_mo_chua_tan_bg_1798448198427.jpg"
)
BG_IMG = PROJ / "bg_giac_mo_9x16.jpg"
MASTER_MP3 = PROJ / "Giac_Mo_Chua_Tan_Namm.mp3"
AUDIO_SRC = PROJ / "Giac_Mo_Chua_Tan_Bridge_TikTok.mp3"
ALIGNED_JSON = PROJ / "_aligned_full_mv.json"
TITLE_PNG = PROJ / "_tmp_gm_title_rgba.png"
ASS_OUT = PROJ / "Giac_Mo_Chua_Tan_TikTok.ass"
SRT_OUT = PROJ / "Giac_Mo_Chua_Tan_TikTok.srt"
MP4_OUT = PROJ / "Giac_Mo_Chua_Tan_TikTok_1080x1920.mp4"
THUMB_OUT = PROJ / "Giac_Mo_Chua_Tan_TikTok_Thumbnail_1080x1920.jpg"
QA_GRID = PROJ / "_qa_giac_mo_tiktok_preview.jpg"
QA_ROLL = PROJ / "_qa_giac_mo_rolling_transition.jpg"

W, H = 1080, 1920
FPS = 30
OFFSET = 144.20
DUR = 62.00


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


def run(cmd, cwd=None):
    res = subprocess.run(
        cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace"
    )
    if res.returncode != 0:
        print("CMD FAILED:", " ".join(str(c) for c in cmd))
        print(res.stdout[-2500:])
        raise RuntimeError(f"Exit code {res.returncode}")
    return res.stdout


def stage_fonts():
    LOCAL_FONTS.mkdir(exist_ok=True)
    for src in FONT_SOURCES:
        dst = LOCAL_FONTS / src.name
        if not dst.exists():
            shutil.copy2(src, dst)


def prepare_audio():
    """Cut exact 62.00s highlight (Bridge -> Final Chorus -> Title Post-Chorus -> Synth Outro) at -15.0 LUFS."""
    af = f"afade=t=in:st=0:d=0.35,afade=t=out:st={DUR - 2.20:.2f}:d=2.20,loudnorm=I=-15.0:TP=-1.5:LRA=9"
    run([
        "ffmpeg", "-y", "-v", "warning",
        "-ss", f"{OFFSET:.2f}", "-t", f"{DUR:.2f}", "-i", str(MASTER_MP3),
        "-af", af, "-ar", "48000", "-ac", "2", "-c:a", "libmp3lame", "-b:a", "320k",
        str(AUDIO_SRC),
    ])
    print(f"Prepared normalized TikTok clip ({DUR:.2f}s, -15.0 LUFS): {AUDIO_SRC.name}")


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
    im = ImageEnhance.Color(im).enhance(1.08)
    im = im.convert("RGBA")

    top_scrim = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    td = ImageDraw.Draw(top_scrim)
    top_end = int(th * 0.28)
    for y in range(0, top_end):
        r = 1.0 - (y / top_end)
        alpha = int(74 * (r ** 1.45))
        td.line([(0, y), (tw, y)], fill=(6, 9, 24, alpha))

    bot_scrim = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bot_scrim)
    bot_start = int(th * 0.72)
    for y in range(bot_start, th):
        r = (y - bot_start) / (th - bot_start)
        alpha = int(180 * (r ** 1.25))
        bd.line([(0, y), (tw, y)], fill=(6, 9, 20, alpha))

    out = Image.alpha_composite(Image.alpha_composite(im, top_scrim), bot_scrim).convert("RGB")
    out.save(dst, quality=96)


def draw_tracked_text(draw, text, y, font, fill, tracking=0, stroke_w=0, stroke_fill=None, shadow_offset=None, shadow_col=None):
    chars = list(text)
    widths = [draw.textbbox((0, 0), c, font=font)[2] - draw.textbbox((0, 0), c, font=font)[0] for c in chars]
    total_w = sum(widths) + tracking * (len(chars) - 1)
    px = (W - total_w) // 2
    for c, cw in zip(chars, widths):
        if shadow_offset and shadow_col:
            draw.text((px + shadow_offset[0], y + shadow_offset[1]), c, font=font, fill=shadow_col)
        if stroke_w > 0 and stroke_fill:
            draw.text((px, y), c, font=font, fill=fill, stroke_width=stroke_w, stroke_fill=stroke_fill)
        else:
            draw.text((px, y), c, font=font, fill=fill)
        px += cw + tracking


def build_title_layer(is_thumb: bool = False) -> Image.Image:
    """Two-tone glowing calligraphy header (RGBA 1080x1920):
    Line 1: 'Giấc Mơ'  (white + cool twilight halo)
    Line 2: 'Chưa Tan' (champagne gold + warm amber halo)
    Hairline golden divider + airy tracked 'NẤMM' (zero box).
    """
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    td = ImageDraw.Draw(txt)

    f_l1 = ImageFont.truetype(str(LOCAL_FONTS / "SVN-Dancing script.ttf"), 144)
    f_l2 = ImageFont.truetype(str(LOCAL_FONTS / "SVN-Dancing script.ttf"), 146)
    f_artist = ImageFont.truetype(str(LOCAL_FONTS / "vnf-quicksand-bold.ttf"), 40)

    def centered(s, y, font, fill, glow_col, stroke_w=2):
        bb = td.textbbox((0, 0), s, font=font)
        x = (W - (bb[2] - bb[0])) // 2 - bb[0]
        gd.text((x, y), s, font=font, fill=glow_col)
        td.text((x + 4, y + 6), s, font=font, fill=(6, 9, 22, 210))
        td.text((x, y), s, font=font, fill=fill, stroke_width=stroke_w, stroke_fill=(10, 14, 28, 175))

    y1 = 152 if not is_thumb else 166
    y2 = y1 + 148
    centered("Giấc Mơ", y1, f_l1, (255, 253, 248, 255), (196, 224, 255, 145), stroke_w=2)
    centered("Chưa Tan", y2, f_l2, (255, 220, 126, 255), (255, 190, 82, 165), stroke_w=2)

    div_y = y2 + 178
    gd.rounded_rectangle([392, div_y - 3, 688, div_y + 5], radius=4, fill=(255, 206, 104, 135))
    td.rounded_rectangle([408, div_y, 672, div_y + 3], radius=2, fill=(255, 224, 138, 236))

    artist_y = div_y + 24
    draw_tracked_text(gd, "NẤMM", artist_y, f_artist, (255, 198, 86, 135), tracking=16)
    draw_tracked_text(
        td, "NẤMM", artist_y, f_artist, (255, 224, 134, 255), tracking=16,
        stroke_w=1, stroke_fill=(10, 14, 26, 185),
        shadow_offset=(3, 4), shadow_col=(6, 10, 20, 215),
    )

    glow = glow.filter(ImageFilter.GaussianBlur(radius=11))
    return Image.alpha_composite(Image.alpha_composite(layer, glow), txt)


def render_spectrum_overlay(out_mov: Path, total_frames: int):
    """40-column LED Dot-Matrix + Peak-Hold FFT equalizer (Mẫu 3)."""
    sr = 48000
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(AUDIO_SRC),
        "-ac", "1", "-ar", str(sr), "-f", "f32le", "pipe:1",
    ])
    samples = np.frombuffer(raw, dtype=np.float32)

    n_fft = 2048
    window = np.hanning(n_fft).astype(np.float32)
    freqs = np.fft.rfftfreq(n_fft, 1.0 / sr)

    half_bars = 20
    edges = np.geomspace(50.0, 8800.0, half_bars + 1)
    band_bins = []
    for k in range(half_bars):
        idx = np.where((freqs >= edges[k]) & (freqs < edges[k + 1]))[0]
        if len(idx) == 0:
            nearest = int(np.argmin(np.abs(freqs - 0.5 * (edges[k] + edges[k + 1]))))
            idx = np.array([nearest])
        band_bins.append(idx)

    raw_levels = np.zeros((total_frames, half_bars), dtype=np.float32)
    hop = sr / FPS
    for f in range(total_frames):
        center = int(round(f * hop))
        st = center - n_fft // 2
        if st < 0:
            seg = np.pad(samples[: st + n_fft], (-st, 0))
        elif st + n_fft > len(samples):
            seg = np.pad(samples[st:], (0, st + n_fft - len(samples)))
        else:
            seg = samples[st : st + n_fft]
        if len(seg) < n_fft:
            seg = np.pad(seg, (0, n_fft - len(seg)))
        spec = np.abs(np.fft.rfft(seg * window))
        for k, idx in enumerate(band_bins):
            raw_levels[f, k] = np.sqrt(np.mean(spec[idx] ** 2)) * (1.0 + 0.036 * k)

    global_p98 = float(np.percentile(raw_levels, 98.5)) + 1e-6
    band_p98 = np.percentile(raw_levels, 98.0, axis=0) + 1e-6
    ref_scale = 0.55 * global_p98 + 0.45 * band_p98
    norm = np.power(np.clip(raw_levels / ref_scale, 0.0, 1.0), 0.76)

    taper = np.array([1.0 - 0.34 * ((k / (half_bars - 1)) ** 1.65) for k in range(half_bars)], dtype=np.float32)
    smoothed = np.zeros_like(norm)
    peaks = np.zeros_like(norm)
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
        if t_sec < 0.35:
            env = t_sec / 0.35
        elif t_sec > DUR - 2.2:
            env = max(0.0, (DUR - t_sec) / 2.2)
        cur_env = cur * env
        smoothed[f] = cur_env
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

    ow, oh = 780, 140
    sw, sh = ow * 2, oh * 2
    total_bars = half_bars * 2
    col_step = 36
    span_w = (total_bars - 1) * col_step
    x0 = (sw - span_w) // 2
    base_y = sh - 34
    dot_r = 7
    row_step = 21
    max_rows = 8

    ff = subprocess.Popen(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "rgba",
            "-s", f"{ow}x{oh}", "-r", str(FPS),
            "-i", "pipe:0",
            "-c:v", "utvideo", "-pix_fmt", "rgba",
            str(out_mov),
        ],
        stdin=subprocess.PIPE,
    )

    for f in range(total_frames):
        half_v = smoothed[f]
        half_p = peaks[f]
        bars = np.concatenate([half_v[::-1], half_v])
        p_bars = np.concatenate([half_p[::-1], half_p])

        t_sec = f / FPS
        env = 1.0
        if t_sec < 0.35:
            env = t_sec / 0.35
        elif t_sec > DUR - 2.2:
            env = max(0.0, (DUR - t_sec) / 2.2)

        glow_layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow_layer)
        core_layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        cd = ImageDraw.Draw(core_layer)

        for bi, (val, pval) in enumerate(zip(bars, p_bars)):
            cx = x0 + bi * col_step
            n_lit = max(1, int(round(val * max_rows))) if env > 0.05 else 0
            for r in range(n_lit):
                cy = base_y - r * row_step
                frac = r / max_rows
                a_core = int((215 + 35 * frac) * env)
                a_glow = int((85 + 75 * frac) * env)
                col = (255, int(214 + 36 * frac), int(112 + 128 * frac), a_core)
                gd.ellipse([cx - dot_r - 5, cy - dot_r - 5, cx + dot_r + 5, cy + dot_r + 5], fill=(255, 190, 74, a_glow))
                cd.ellipse([cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r], fill=col)

            if env > 0.05:
                peak_row = max(float(n_lit) + 0.55, pval * max_rows + 0.95)
                peak_row = min(float(max_rows) + 1.4, peak_row)
                py = int(round(base_y - peak_row * row_step))
                gd.ellipse([cx - dot_r - 6, py - dot_r - 6, cx + dot_r + 6, py + dot_r + 6], fill=(170, 224, 255, int(165 * env)))
                cd.ellipse([cx - dot_r, py - dot_r, cx + dot_r, py + dot_r], fill=(255, 255, 255, int(250 * env)))

        glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=8))
        frame_lo = Image.alpha_composite(glow_layer, core_layer).resize((ow, oh), Image.Resampling.LANCZOS)
        ff.stdin.write(frame_lo.tobytes())

    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError("Spectrum FFmpeg pipe failed")
    print(f"Rendered 9:16 40-col LED Dot-Matrix Peak-Hold overlay ({total_frames} frames)")


def build_ass_and_srt():
    aligned = json.loads(ALIGNED_JSON.read_text(encoding="utf-8"))
    # Select the Bridge -> Final Chorus -> Title Post-Chorus lines (section == "bridge_fc")
    clip_lines = []
    for item in aligned["lines"]:
        if item["section"] == "bridge_fc":
            rel_words = [
                (w["w"], round(max(0.0, float(w["s"]) - OFFSET), 3), round(max(0.06, float(w["e"]) - OFFSET), 3))
                for w in item["words"]
            ]
            clip_lines.append((bool(item["is_hook"]), rel_words))

    header = """[Script Info]
Title: Giấc Mơ Chưa Tan - Nấmm (TikTok 9:16 Lyric Video)
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: LyricRoll,Anton,50,&H0076D8FF,&H00FFFDF8,&H180B0D18,&HA8000000,0,0,0,0,100,100,0.5,0,1,3.0,4.2,5,44,44,40,1
Style: OutroNote,VNF Quicksand,30,&H00FAF3E6,&H00FAF3E6,&H280A0C16,&H98000000,0,-1,0,0,100,100,1.6,0,1,1.8,2.8,5,40,40,40,1
Style: VectorFX,Arial,20,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    rng = random.Random(20261228)

    # 1. Floating warm amber & cyan twilight dreamlight bokeh orbs
    orb_shape = "m 0 -8 b 4 -8 8 -4 8 0 b 8 4 4 8 0 8 b -4 8 -8 4 -8 0 b -8 -4 -4 -8 0 -8"
    for _ in range(28):
        t = rng.uniform(0.0, 3.6)
        while t < DUR - 0.6:
            life = rng.uniform(4.2, 7.0)
            en = min(DUR, t + life)
            x1 = rng.randint(40, 1040)
            y1 = rng.randint(240, 1840)
            dx = rng.randint(-70, 70)
            dy = rng.randint(-190, -70)
            x2 = max(20, min(1060, x1 + dx))
            y2 = max(40, min(1880, y1 + dy))
            sc = rng.randint(34, 98)
            fade_ms = int(min(1300, (en - t) * 400))
            col = rng.choice(["&H0080DCFF", "&H009CE8FF", "&H00FFE2C4", "&H0070C6FF"])
            events.append(
                f"Dialogue: 0,{fmt_ass(t)},{fmt_ass(en)},VectorFX,,0,0,0,,"
                f"{{\\an5\\move({x1},{y1},{x2},{y2})\\1c{col}\\3c&H805AAEFF&\\bord2.0\\blur5.0"
                f"\\alpha&H66&\\fad({fade_ms},{fade_ms})\\fscx{sc}\\fscy{sc}"
                f"\\t(0,{int(life*500)},\\fscx{int(sc*1.28)}\\fscy{int(sc*1.28)})"
                f"\\t({int(life*500)},{int(life*1000)},\\fscx{int(sc*0.72)}\\fscy{int(sc*0.72)})"
                f"\\p1}}{orb_shape}{{\\p0}}"
            )
            t = en + rng.uniform(0.25, 1.6)

    # 2. Twinkling 4-point twilight stars framing the stacked calligraphy title
    star_shape = "m 0 -14 b 2 -4 4 -2 14 0 b 4 2 2 4 0 14 b -2 4 -4 2 -14 0 b -4 -2 -2 -4 0 -14"
    star_spots = [
        (146, 204, 0.2, 82), (934, 210, 1.3, 84),
        (240, 502, 2.1, 62), (840, 496, 0.8, 66),
    ]
    for sx, sy, phase, max_sc in star_spots:
        t = phase
        while t < DUR - 0.6:
            en = min(DUR, t + 2.5)
            events.append(
                f"Dialogue: 2,{fmt_ass(t)},{fmt_ass(en)},VectorFX,,0,0,0,,"
                f"{{\\an5\\pos({sx},{sy})\\1c&H00D4F2FF&\\3c&H8078D2FF&\\bord1.4\\blur3.0"
                f"\\fad(800,900)\\fscx22\\fscy22"
                f"\\t(0,1150,\\fscx{max_sc}\\fscy{max_sc}\\frz35)"
                f"\\t(1150,2500,\\fscx18\\fscy18\\frz70)\\p1}}{star_shape}{{\\p0}}"
            )
            t += 3.8

    # 3. Continuous 3-stage rolling conveyor-belt Anton karaoke lyrics
    Y_EXIT   = 1564
    Y_ACTIVE = 1630
    Y_NEXT   = 1696
    Y_ENTER  = 1748

    WAIT_SCALE = 66
    EXIT_SCALE = 84
    WAIT_ALPHA = "&H5C&"
    TRANS_MS   = 280
    EXIT_SEC   = 0.35

    n = len(clip_lines)
    starts = [round(max(0.0, words[0][1]), 2) for _, words in clip_lines]
    ends = [starts[i + 1] if i + 1 < n else round(clip_lines[i][1][-1][2] + 0.85, 2) for i in range(n)]

    srt_entries = []
    for i, (is_hook, words) in enumerate(clip_lines):
        st = starts[i]
        en = ends[i]
        plain_text = " ".join(w[0] for w in words)

        kf_parts = []
        for wi, (wtext, ws, we) in enumerate(words):
            rel_s = max(0.0, ws)
            rel_e = max(rel_s + 0.06, we)
            if wi + 1 < len(words):
                next_s = max(rel_e, words[wi + 1][1])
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
            stage1_tag = (
                f"{{\\an5\\move(540,{Y_ENTER},540,{Y_NEXT},0,{TRANS_MS})"
                f"\\1c{white_col}\\fscx{WAIT_SCALE}\\fscy{WAIT_SCALE}"
                f"\\alpha&HFF&\\t(0,{TRANS_MS},0.65,\\alpha{WAIT_ALPHA})}}"
            )
            events.append(
                f"Dialogue: 3,{fmt_ass(prev_st)},{fmt_ass(st)},LyricRoll,,0,0,0,,{stage1_tag}{plain_text}"
            )

        if i == 0:
            stage2_tag = (
                f"{{\\an5\\move(540,{Y_ACTIVE + 32},540,{Y_ACTIVE},0,260)"
                f"\\1c{gold_col}\\2c{white_col}"
                f"\\fscx92\\fscy92\\t(0,260,0.65,\\fscx{active_scale}\\fscy{active_scale})"
                f"\\alpha&HAA&\\t(0,220,\\alpha&H00&)}}"
            )
        else:
            stage2_tag = (
                f"{{\\an5\\move(540,{Y_NEXT},540,{Y_ACTIVE},0,{TRANS_MS})"
                f"\\1c{gold_col}\\2c{white_col}"
                f"\\fscx{WAIT_SCALE}\\fscy{WAIT_SCALE}"
                f"\\t(0,{TRANS_MS},0.65,\\fscx{active_scale}\\fscy{active_scale})"
                f"\\alpha{WAIT_ALPHA}\\t(0,{int(TRANS_MS * 0.85)},\\alpha&H00&)}}"
            )
        events.append(
            f"Dialogue: 4,{fmt_ass(st)},{fmt_ass(en)},LyricRoll,,0,0,0,,{stage2_tag}{karaoke_str}"
        )

        exit_end = min(DUR, en + EXIT_SEC)
        exit_ms = int(round((exit_end - en) * 1000))
        stage3_tag = (
            f"{{\\an5\\move(540,{Y_ACTIVE},540,{Y_EXIT},0,{exit_ms})"
            f"\\1c{gold_col}\\fscx{active_scale}\\fscy{active_scale}\\alpha&H00&"
            f"\\t(0,{exit_ms},0.75,\\fscx{EXIT_SCALE}\\fscy{EXIT_SCALE}\\alpha&HFF&)}}"
        )
        events.append(
            f"Dialogue: 3,{fmt_ass(en)},{fmt_ass(exit_end)},LyricRoll,,0,0,0,,{stage3_tag}{plain_text}"
        )

        srt_entries.append(f"{i + 1}\n{fmt_srt(st)} --> {fmt_srt(en)}\n{plain_text}\n")

    # Gentle closing tagline during synth outro (48.0s -> 60.5s)
    events.append(
        f"Dialogue: 4,{fmt_ass(48.0)},{fmt_ass(DUR - 1.5)},OutroNote,,0,0,0,,"
        f"{{\\an5\\move(540,1648,540,1630,0,600)\\fad(800,1500)}}"
        f"Giấc Mơ Chưa Tan  •  Nấmm"
    )

    ASS_OUT.write_text(header + "\n".join(events) + "\n", encoding="utf-8-sig")
    SRT_OUT.write_text("\n".join(srt_entries), encoding="utf-8")
    print(f"Wrote {ASS_OUT.name} ({len(events)} events, {n} rolling lines) and {SRT_OUT.name}")


def render_thumbnail():
    """Matching 1080x1920 TikTok cover thumbnail for 'Giấc Mơ Chưa Tan'."""
    im = Image.open(BG_IMG).convert("RGB")
    src_r, dst_r = im.width / im.height, W / H
    if src_r > dst_r:
        nw = int(im.height * dst_r)
        im = im.crop(((im.width - nw) // 2, 0, (im.width + nw) // 2, im.height))
    else:
        nh = int(im.width / dst_r)
        im = im.crop((0, (im.height - nh) // 2, im.width, (im.height + nh) // 2))

    im = im.resize((int(W * 1.05), int(H * 1.05)), Image.Resampling.LANCZOS)
    cx = (im.width - W) // 2
    cy_crop = int((im.height - H) * 0.50)
    im = im.crop((cx, cy_crop, cx + W, cy_crop + H))
    im = ImageEnhance.Contrast(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(1.08)
    im = im.convert("RGBA")

    top_scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd1 = ImageDraw.Draw(top_scrim)
    for y in range(0, int(H * 0.28)):
        r = 1.0 - y / (H * 0.28)
        sd1.line([(0, y), (W, y)], fill=(6, 9, 24, int(86 * (r ** 1.45))))

    bot_scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd2 = ImageDraw.Draw(bot_scrim)
    bot_start = int(H * 0.72)
    for y in range(bot_start, H):
        r = (y - bot_start) / (H - bot_start)
        sd2.line([(0, y), (W, y)], fill=(6, 9, 20, int(190 * (r ** 1.25))))

    im = Image.alpha_composite(Image.alpha_composite(im, top_scrim), bot_scrim)
    im = Image.alpha_composite(im, build_title_layer(is_thumb=True))

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(txt)

    # 40-column LED Dot-Matrix + Peak-Hold emblem below shoes
    half_bars = 20
    total_bars = half_bars * 2
    col_step = 18
    span = (total_bars - 1) * col_step
    x0 = (W - span) // 2
    base_y = 1554
    dot_r = 4
    row_step = 11
    max_rows = 8
    for bi in range(total_bars):
        d_center = abs(bi - (half_bars - 0.5)) / half_bars
        wave = (0.48 + 0.52 * abs(math.sin(bi * 0.45 + 0.6))) * (1.0 - 0.62 * (d_center ** 1.35))
        n_lit = max(1, int(round(wave * max_rows)))
        bx = x0 + bi * col_step
        for r in range(n_lit):
            cy_d = base_y - r * row_step
            frac = r / max_rows
            col = (255, int(214 + 36 * frac), int(112 + 128 * frac), 242)
            gd.ellipse([bx - dot_r - 3, cy_d - dot_r - 3, bx + dot_r + 3, cy_d + dot_r + 3], fill=(255, 190, 74, 120))
            td.ellipse([bx - dot_r, cy_d - dot_r, bx + dot_r, cy_d + dot_r], fill=col)
        peak_r = min(max_rows + 1, n_lit + 1 + (bi % 2))
        py_d = base_y - peak_r * row_step
        gd.ellipse([bx - dot_r - 3, py_d - dot_r - 3, bx + dot_r + 3, py_d + dot_r + 3], fill=(170, 224, 255, 175))
        td.ellipse([bx - dot_r, py_d - dot_r, bx + dot_r, py_d + dot_r], fill=(255, 255, 255, 252))

    f_hook = ImageFont.truetype(str(LOCAL_FONTS / "Anton-Regular.ttf"), 46)
    hook_txt = "\u201cGiữ anh ở lại trong giấc mơ chưa kịp tan...\u201d"
    bb = td.textbbox((0, 0), hook_txt, font=f_hook)
    hx = (W - (bb[2] - bb[0])) // 2 - bb[0]
    hy = 1608
    gd.text((hx, hy), hook_txt, font=f_hook, fill=(255, 194, 72, 130))
    td.text((hx + 4, hy + 5), hook_txt, font=f_hook, fill=(6, 10, 20, 220))
    td.text((hx, hy), hook_txt, font=f_hook, fill=(255, 220, 118, 255), stroke_width=3, stroke_fill=(10, 14, 24, 200))

    def draw_star(cx_s, cy_s, r, alpha=205):
        pts = []
        for k in range(8):
            ang = k * math.pi / 4
            rad = r if k % 2 == 0 else r * 0.22
            pts.append((cx_s + math.cos(ang) * rad, cy_s + math.sin(ang) * rad))
        gd.polygon(pts, fill=(255, 232, 160, alpha))
        td.polygon(pts, fill=(255, 251, 235, alpha))

    draw_star(140, 208, 15, 195)
    draw_star(940, 214, 17, 205)
    draw_star(238, 500, 12, 175)
    draw_star(842, 496, 13, 180)

    glow = glow.filter(ImageFilter.GaussianBlur(radius=9))
    final = Image.alpha_composite(Image.alpha_composite(im, glow), txt).convert("RGB")
    final.save(THUMB_OUT, quality=96)
    print("Saved 9:16 thumbnail:", THUMB_OUT)


def render_video():
    shutil.copy2(SRC_ART, BG_IMG)
    stage_fonts()
    prepare_audio()
    canvas = PROJ / "_tmp_gm_canvas_9x16.jpg"
    spec_mov = PROJ / "_tmp_gm_spectrum_9x16.mkv"
    prepare_canvas(BG_IMG, canvas)

    build_title_layer(is_thumb=False).save(TITLE_PNG)

    total_frames = int(round(DUR * FPS))
    render_spectrum_overlay(spec_mov, total_frames)

    p = f"(0.5-0.5*cos(PI*on/{total_frames}))"
    z = f"1.04+0.06*{p}"
    x = f"(iw-iw/zoom)*(0.50+0.025*sin(2*PI*on/{total_frames}))"
    y = f"(ih-ih/zoom)*(0.52-0.08*{p})"

    ass_esc = str(ASS_OUT).replace("\\", "/").replace(":", "\\:")
    fonts_esc = str(LOCAL_FONTS).replace("\\", "/").replace(":", "\\:")

    fade_out_st = DUR - 2.2
    fc = (
        f"[0:v]zoompan=z='{z}':x='{x}':y='{y}':d={total_frames}:s={W}x{H}:fps={FPS},"
        f"setpts=PTS-STARTPTS[bg];"
        f"[1:v]setpts=PTS-STARTPTS[spec];"
        f"[2:v]format=rgba,fade=t=in:st=0:d=0.60:alpha=1,fade=t=out:st={fade_out_st:.2f}:d=2.00:alpha=1[title];"
        f"[bg][spec]overlay=(W-w)/2:1420:shortest=1[bg_s];"
        f"[bg_s][title]overlay=0:0:shortest=1,"
        f"subtitles='{ass_esc}':fontsdir='{fonts_esc}',"
        f"fade=t=in:st=0:d=0.40,fade=t=out:st={fade_out_st:.2f}:d=2.20,"
        f"format=yuv420p[vout]"
    )

    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-i", str(canvas),
        "-i", str(spec_mov),
        "-loop", "1", "-framerate", str(FPS), "-i", str(TITLE_PNG),
        "-i", str(AUDIO_SRC),
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "3:a",
        "-c:v", "libx264", "-crf", "18", "-preset", "medium",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        "-shortest",
        str(MP4_OUT),
    ]
    print("Rendering 1080x1920 Giấc Mơ Chưa Tan TikTok Lyric Video...")
    run(cmd)
    canvas.unlink(missing_ok=True)
    spec_mov.unlink(missing_ok=True)
    TITLE_PNG.unlink(missing_ok=True)
    print("Rendered:", MP4_OUT)


def qa_verify():
    probe = run([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,size:stream=codec_name,width,height,r_frame_rate,nb_frames,sample_rate,channels",
        "-of", "default=noprint_wrappers=1",
        str(MP4_OUT),
    ])
    print("\n--- FFPROBE 9:16 ---\n" + probe.strip())
    run(["ffmpeg", "-v", "error", "-xerror", "-i", str(MP4_OUT), "-f", "null", "-"])
    print("FULL DECODE CHECK 9:16: OK (0 errors)")

    stamps = [8.5, 20.5, 31.5, 42.5]
    thumbs = []
    for idx, ts in enumerate(stamps):
        tmp = PROJ / f"_qa_gmf{idx}.jpg"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(MP4_OUT), "-frames:v", "1", "-q:v", "2", str(tmp)])
        thumbs.append(Image.open(tmp).resize((540, 960), Image.Resampling.LANCZOS))
        tmp.unlink(missing_ok=True)
    grid = Image.new("RGB", (540 * 4, 960), (0, 0, 0))
    for idx, im in enumerate(thumbs):
        grid.paste(im, (idx * 540, 0))
    grid.save(QA_GRID, quality=92)
    print("Saved 9:16 QA grid:", QA_GRID)

    roll_ts = [18.65, 18.92, 19.08, 19.35]
    crops = []
    for idx, ts in enumerate(roll_ts):
        tmp = PROJ / f"_qa_gmr{idx}.jpg"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(MP4_OUT), "-frames:v", "1", "-q:v", "2", str(tmp)])
        im = Image.open(tmp).crop((0, 1415, 1080, 1835)).resize((540, 210), Image.Resampling.LANCZOS)
        crops.append(im)
        tmp.unlink(missing_ok=True)
    rgrid = Image.new("RGB", (540 * 4, 210), (0, 0, 0))
    for idx, im in enumerate(crops):
        rgrid.paste(im, (idx * 540, 0))
    rgrid.save(QA_ROLL, quality=92)
    print("Saved 9:16 rolling QA strip:", QA_ROLL)


def main():
    stage_fonts()
    build_ass_and_srt()
    render_video()
    render_thumbnail()
    qa_verify()


if __name__ == "__main__":
    main()
