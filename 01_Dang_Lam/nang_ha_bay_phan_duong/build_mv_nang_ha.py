# -*- coding: utf-8 -*-
"""Build Full 16:9 Official MV (1920x1080 @ 30fps, 176.16s) + 9:16 TikTok/Shorts Highlight
(1080x1920 @ 30fps, 58.10s: 0:47.70 -> 1:45.80) + Matching Thumbnails + QA Grids
for 'Nắng Hạ Bảy Phần Đường' — Nấmm Music.

Features:
- 100% native 1.0x speed across all 8 Full HD Veo 3 clips (zero choppy slow-stretch)
- Exact border-free crop (1728x972 exact 16:9) + delogo removing the bottom-right sparkle
- Word-by-word Anton 3-stage rolling karaoke aligned via faster-whisper (interlude-aware)
- Nấmm Music signature glowing two-tone SVN-Dancing Script title + VNF Quicksand NẤMM (no box)
- Live 40-column LED Dot-Matrix + Peak-Hold FFT equalizer (Mẫu 3)
- Two-pass linear EBU R128 loudness normalization to -15.0 LUFS, AAC 256k 48kHz, H.264 CRF 18 BT.709
"""
import json
import math
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

PROJ = Path(__file__).resolve().parent
CLIPS_DIR = PROJ / "veo3_clips"
LOCAL_FONTS = PROJ / "_fonts"
FONT_SOURCES = [
    Path(r"C:\Windows\Fonts\SVN-Dancing script.ttf"),
    Path(r"C:\Windows\Fonts\vnf-quicksand-bold.ttf"),
    Path(r"D:\YouTube-Studio\Voxel-Studio\Goc-Pho-Ky-La\fonts\Anton-Regular.ttf"),
]

AUDIO_SRC = PROJ / "Nang_Ha_Bay_Phan_Duong_Namm.mp3"
ALIGNED_JSON = PROJ / "_aligned_full_mv.json"

OUT_16X9 = PROJ / "Nang_Ha_Bay_Phan_Duong_Namm_Official_MV_1080p.mp4"
ASS_16X9 = PROJ / "Nang_Ha_Bay_Phan_Duong_Full.ass"
SRT_16X9 = PROJ / "Nang_Ha_Bay_Phan_Duong_Full.srt"
THUMB_16X9 = PROJ / "Nang_Ha_Bay_Phan_Duong_YouTube_Thumbnail_1080p.jpg"
QA_16X9 = PROJ / "_qa_full_mv_preview.jpg"

OUT_9X16 = PROJ / "Nang_Ha_Bay_Phan_Duong_TikTok_1080x1920.mp4"
ASS_9X16 = PROJ / "Nang_Ha_Bay_Phan_Duong_TikTok.ass"
SRT_9X16 = PROJ / "Nang_Ha_Bay_Phan_Duong_TikTok.srt"
THUMB_9X16 = PROJ / "Nang_Ha_Bay_Phan_Duong_TikTok_Thumbnail_1080x1920.jpg"
QA_9X16 = PROJ / "_qa_tiktok_preview.jpg"

FPS = 30
TT_OFFSET = 47.50
TT_DUR = 58.60  # 0:47.50 -> 1:46.10 ("Hey! Hey!" -> Chorus 1 -> Post-Chorus -> Verse 2 -> Chorus 2)

# Exact 1.0x native-speed beat-synced timeline (sum == 176.16s exact)
# Tuple: (clip_name, start_s, end_s, crop_y)
TIMELINE = [
    # 0:00.00 - 0:08.50 (8.50s) Opening vocal-chop teasers (5 x 1.70s)
    ("clip04.mp4", 6.50, 8.20, 54),
    ("clip02.mp4", 5.20, 6.90, 54),
    ("clip07.mp4", 0.40, 2.10, 54),
    ("clip06.mp4", 3.20, 4.90, 54),
    ("clip07.mp4", 6.80, 8.50, 54),
    # 0:08.50 - 0:22.00 (13.50s) Intro Campus Story
    ("clip01.mp4", 1.50, 15.00, 54),
    # 0:22.00 - 0:34.60 (12.60s) Verse 1
    ("clip02.mp4", 0.00, 12.60, 54),
    # 0:34.60 - 0:48.80 (14.20s) Pre-Chorus + "Hey! Hey!"
    ("clip03.mp4", 0.80, 15.00, 54),
    # 0:48.80 - 1:01.40 (12.60s) Chorus 1
    ("clip04.mp4", 2.40, 15.00, 54),
    # 1:01.40 - 1:18.10 (16.70s) Post-Chorus
    ("clip05.mp4", 2.40, 15.00, 54),
    ("clip02.mp4", 12.60, 14.65, 54),
    ("clip07.mp4", 12.95, 15.00, 54),
    # 1:18.10 - 1:33.10 (15.00s) Verse 2 + Break ("Một, hai, ba!")
    ("clip06.mp4", 0.00, 15.00, 54),
    # 1:33.10 - 1:45.60 (12.50s) Chorus 2
    ("clip07.mp4", 0.00, 12.50, 54),
    # 1:45.60 - 2:01.80 (16.20s) Final Chorus Sunset
    ("clip08.mp4", 0.00, 13.80, 56),
    ("clip05.mp4", 10.20, 12.60, 54),
    # 2:01.80 - 2:15.30 (13.50s) Electric Guitar Solo Fast Montage (9 x 1.50s)
    ("clip03.mp4", 7.00, 8.50, 54),
    ("clip04.mp4", 9.00, 10.50, 54),
    ("clip07.mp4", 0.50, 2.00, 54),
    ("clip06.mp4", 0.50, 2.00, 54),
    ("clip02.mp4", 7.00, 8.50, 54),
    ("clip06.mp4", 3.30, 4.80, 54),
    ("clip07.mp4", 7.00, 8.50, 54),
    ("clip03.mp4", 13.50, 15.00, 54),
    ("clip06.mp4", 13.50, 15.00, 54),
    # 2:15.30 - 2:27.90 (12.60s) Chorus 3
    ("clip04.mp4", 3.00, 6.20, 54),
    ("clip07.mp4", 3.00, 6.20, 54),
    ("clip05.mp4", 5.50, 8.70, 54),
    ("clip04.mp4", 11.50, 14.50, 54),
    # 2:27.90 - 2:41.70 (13.80s) Chorus 4 Grand Finale
    ("clip07.mp4", 0.20, 3.00, 54),
    ("clip06.mp4", 6.50, 9.50, 54),
    ("clip04.mp4", 8.50, 11.50, 54),
    ("clip05.mp4", 12.00, 14.80, 54),
    ("clip07.mp4", 12.50, 14.70, 54),
    # 2:41.70 - 2:56.16 (14.46s) Outro Sunset Closure
    ("clip01.mp4", 11.00, 14.20, 54),
    ("clip08.mp4", 3.74, 15.00, 56),
]


def run(cmd):
    res = subprocess.run(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace"
    )
    if res.returncode != 0:
        print("CMD FAILED:", " ".join(str(c) for c in cmd))
        print(res.stdout[-3000:])
        raise RuntimeError(f"Exit code {res.returncode}")
    return res.stdout


def fmt_ass(sec: float) -> str:
    cs = int(round(max(0.0, sec) * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def fmt_srt(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def stage_fonts():
    LOCAL_FONTS.mkdir(exist_ok=True)
    for src in FONT_SOURCES:
        dst = LOCAL_FONTS / src.name
        if not dst.exists():
            shutil.copy2(src, dst)


def normalize_audio_2pass(src: Path, dst: Path, start: float = None, dur: float = None, fade_in: float = 0.0, fade_out: float = 0.0):
    """Two-pass linear FFmpeg loudnorm to exact -15.0 LUFS / -1.5 dBTP / LRA 9."""
    trim_args = []
    if start is not None:
        trim_args += ["-ss", f"{start:.3f}"]
    if dur is not None:
        trim_args += ["-t", f"{dur:.3f}"]

    fades = []
    if fade_in > 0:
        fades.append(f"afade=t=in:st=0:d={fade_in:.2f}")
    if fade_out > 0 and dur is not None:
        fades.append(f"afade=t=out:st={dur - fade_out:.2f}:d={fade_out:.2f}")
    fade_prefix = (",".join(fades) + ",") if fades else ""

    pass1 = run([
        "ffmpeg", "-y", "-hide_banner",
        *trim_args, "-i", str(src), "-vn",
        "-af", f"{fade_prefix}loudnorm=I=-15.0:TP=-1.5:LRA=9:print_format=json",
        "-f", "null", "-",
    ])
    m = re.search(r"\{\s*\"input_i\".*?\}", pass1, re.S)
    if not m:
        raise RuntimeError("loudnorm pass1 JSON not found:\n" + pass1[-1000:])
    stats = json.loads(m.group(0))
    ln = (
        f"{fade_prefix}loudnorm=I=-15.0:TP=-1.5:LRA=9:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true"
    )
    run([
        "ffmpeg", "-y", "-v", "warning",
        *trim_args, "-i", str(src), "-vn",
        "-af", ln, "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
        str(dst),
    ])
    print(f"Normalized (2-pass linear, input {stats['input_i']} LUFS -> -15.0 LUFS): {dst.name}")


def assemble_clean_master_16x9(out_mp4: Path):
    """Concatenate all 36 native-1.0x segments with delogo + exact 16:9 border-free crop."""
    total_dur = sum(e - s for _, s, e, _ in TIMELINE)
    print(f"Assembling clean 16:9 track: {len(TIMELINE)} segments, total = {total_dur:.3f}s")
    assert abs(total_dur - 176.16) < 0.05, f"Timeline mismatch: {total_dur}"

    seg_dir = PROJ / "_tmp_segs"
    seg_dir.mkdir(exist_ok=True)
    concat_txt = seg_dir / "list.txt"
    lines = []

    for idx, (fn, s, e, cy) in enumerate(TIMELINE):
        dur = round(e - s, 4)
        seg_out = seg_dir / f"seg_{idx:02d}.mp4"
        src = CLIPS_DIR / fn
        vf = (
            f"delogo=x=1696:y=856:w=84:h=84,"
            f"crop=1728:972:96:{cy},"
            f"scale=1920:1080:flags=lanczos,"
            f"fps={FPS},setpts=PTS-STARTPTS,format=yuv420p"
        )
        run([
            "ffmpeg", "-y", "-v", "warning",
            "-ss", f"{s:.3f}", "-t", f"{dur:.3f}", "-i", str(src),
            "-vf", vf, "-an",
            "-c:v", "libx264", "-crf", "14", "-preset", "veryfast",
            "-pix_fmt", "yuv420p", "-colorspace", "bt709",
            "-color_primaries", "bt709", "-color_trc", "bt709",
            str(seg_out),
        ])
        lines.append(f"file '{seg_out.as_posix()}'")

    concat_txt.write_text("\n".join(lines) + "\n", encoding="utf-8")
    run([
        "ffmpeg", "-y", "-v", "warning",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", str(out_mp4),
    ])
    shutil.rmtree(seg_dir, ignore_errors=True)
    print(f"Built clean border/watermark-free 16:9 master track: {out_mp4.name}")


def make_scrim_png(w: int, h: int, top_end_frac: float, top_max_a: int, bot_start_frac: float, bot_max_a: int, out_png: Path):
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    if top_max_a > 0:
        te = int(h * top_end_frac)
        for y in range(te):
            r = 1.0 - (y / te)
            d.line([(0, y), (w, y)], fill=(8, 12, 22, int(top_max_a * (r ** 1.45))))
    if bot_max_a > 0:
        bs = int(h * bot_start_frac)
        for y in range(bs, h):
            r = (y - bs) / (h - bs)
            d.line([(0, y), (w, y)], fill=(8, 10, 18, int(bot_max_a * (r ** 1.25))))
    ov.save(out_png)


def make_hero_title_png(w: int, h: int, cx: int, y_top: int, scale: float, out_png: Path,
                        eyebrow: str = None, hook_text: str = None, hook_y: int = None, include_eq: bool = False):
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    txt = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    td = ImageDraw.Draw(txt)

    f_eye = ImageFont.truetype(str(LOCAL_FONTS / "vnf-quicksand-bold.ttf"), int(25 * scale))
    f_l1 = ImageFont.truetype(str(LOCAL_FONTS / "SVN-Dancing script.ttf"), int(134 * scale))
    f_l2 = ImageFont.truetype(str(LOCAL_FONTS / "SVN-Dancing script.ttf"), int(110 * scale))
    f_a = ImageFont.truetype(str(LOCAL_FONTS / "vnf-quicksand-bold.ttf"), int(40 * scale))

    def dt(text, cx_pos, y, font, fill, glow_c=None, glow_r=0, sw=2, tr=0, sh=(4, 6)):
        if tr > 0:
            ws = [td.textbbox((0, 0), c, font=font)[2] - td.textbbox((0, 0), c, font=font)[0] for c in text]
            px = cx_pos - (sum(ws) + tr * (len(text) - 1)) // 2
            for c, cw in zip(text, ws):
                if glow_c:
                    gd.text((px, y), c, font=font, fill=glow_c, stroke_width=glow_r, stroke_fill=glow_c)
                td.text((px + sh[0], y + sh[1]), c, font=font, fill=(10, 12, 22, 225))
                td.text((px, y), c, font=font, fill=fill, stroke_width=sw, stroke_fill=(18, 16, 26, 195))
                px += cw + tr
            return
        bb = td.textbbox((0, 0), text, font=font)
        x = cx_pos - (bb[2] - bb[0]) // 2 - bb[0]
        if glow_c:
            gd.text((x, y), text, font=font, fill=glow_c, stroke_width=glow_r, stroke_fill=glow_c)
        td.text((x + sh[0], y + sh[1]), text, font=font, fill=(10, 12, 22, 230))
        td.text((x, y), text, font=font, fill=fill, stroke_width=sw, stroke_fill=(18, 16, 26, 195))

    y = y_top
    if eyebrow:
        line_w = int(92 * scale)
        gap = int(140 * scale)
        td.rounded_rectangle([cx - gap - line_w, y + int(15 * scale), cx - gap, y + int(18 * scale)], radius=1, fill=(255, 222, 134, 225))
        td.rounded_rectangle([cx + gap, y + int(15 * scale), cx + gap + line_w, y + int(18 * scale)], radius=1, fill=(255, 222, 134, 225))
        dt(eyebrow, cx, y, f_eye, (255, 248, 226, 255), glow_c=(255, 196, 108, 145), glow_r=max(2, int(4 * scale)), sw=1, tr=max(3, int(6 * scale)), sh=(2, 3))
        y += int(46 * scale)

    dt("Nắng Hạ", cx, y, f_l1, (255, 254, 250, 255), glow_c=(176, 222, 255, 165), glow_r=int(10 * scale), sw=max(2, int(3 * scale)), sh=(4, 7))
    y += int(146 * scale)
    dt("Bảy Phần Đường", cx, y, f_l2, (255, 214, 124, 255), glow_c=(255, 162, 82, 190), glow_r=int(11 * scale), sw=max(2, int(3 * scale)), sh=(4, 7))
    y += int(144 * scale)

    hw = int(140 * scale)
    gd.rounded_rectangle([cx - hw - 10, y - 2, cx + hw + 10, y + 6], radius=4, fill=(255, 194, 82, 180))
    td.rounded_rectangle([cx - hw, y, cx + hw, y + 4], radius=2, fill=(255, 226, 142, 242))
    y += int(20 * scale)

    dt("NẤMM", cx, y, f_a, (255, 232, 152, 255), glow_c=(255, 178, 72, 170), glow_r=max(3, int(7 * scale)), sw=max(1, int(2 * scale)), tr=int(16 * scale), sh=(3, 5))

    if include_eq:
        ey_base = y + int(128 * scale)
        half_bars = 20
        total_bars = half_bars * 2
        col_step = int(14 * scale)
        span = (total_bars - 1) * col_step
        x0 = cx - span // 2
        dot_r = max(2, int(3 * scale))
        row_step = int(9 * scale)
        max_rows = 7
        for bi in range(total_bars):
            d_c = abs(bi - (half_bars - 0.5)) / half_bars
            wv = (0.45 + 0.55 * abs(math.sin(bi * 0.45 + 0.6))) * (1.0 - 0.6 * (d_c ** 1.35))
            n_lit = max(1, int(round(wv * max_rows)))
            bx = x0 + bi * col_step
            for r in range(n_lit):
                cy_d = ey_base - r * row_step
                frac = r / max_rows
                col = (255, int(208 + 42 * frac), int(116 + 124 * frac), 242)
                gd.ellipse([bx - dot_r - 3, cy_d - dot_r - 3, bx + dot_r + 3, cy_d + dot_r + 3], fill=(255, 178, 80, 125))
                td.ellipse([bx - dot_r, cy_d - dot_r, bx + dot_r, cy_d + dot_r], fill=col)
            peak_r = min(max_rows + 1, n_lit + 1 + (bi % 2))
            py_d = ey_base - peak_r * row_step
            gd.ellipse([bx - dot_r - 3, py_d - dot_r - 3, bx + dot_r + 3, py_d + dot_r + 3], fill=(176, 228, 255, 180))
            td.ellipse([bx - dot_r, py_d - dot_r, bx + dot_r, py_d + dot_r], fill=(255, 255, 255, 252))

    if hook_text and hook_y is not None:
        f_h = ImageFont.truetype(str(LOCAL_FONTS / "Anton-Regular.ttf"), int(46 * min(1.0, scale + 0.1)))
        dt(hook_text, w // 2, hook_y, f_h, (255, 220, 124, 255), glow_c=(255, 172, 68, 155), glow_r=6, sw=3, sh=(3, 5))

    glow = glow.filter(ImageFilter.GaussianBlur(radius=int(13 * scale)))
    out = Image.alpha_composite(glow, txt)
    out.save(out_png)
    return out


def make_brand_corner_png(w: int, h: int, out_png: Path):
    """Subtle top-left translucent NẤMM watermark (zero box)."""
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    txt = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    td = ImageDraw.Draw(txt)
    f = ImageFont.truetype(str(LOCAL_FONTS / "vnf-quicksand-bold.ttf"), 28)
    px, py = 46, 30
    tr = 11
    for c in "NẤMM":
        cw = td.textbbox((0, 0), c, font=f)[2] - td.textbbox((0, 0), c, font=f)[0]
        gd.text((px, py), c, font=f, fill=(255, 198, 96, 120), stroke_width=5, stroke_fill=(255, 198, 96, 120))
        td.text((px + 2, py + 2), c, font=f, fill=(8, 10, 18, 145))
        td.text((px, py), c, font=f, fill=(255, 240, 192, 220), stroke_width=1, stroke_fill=(12, 14, 24, 150))
        px += cw + tr
    glow = glow.filter(ImageFilter.GaussianBlur(radius=8))
    Image.alpha_composite(glow, txt).save(out_png)


def render_spectrum_overlay(norm_wav: Path, out_mov: Path, dur: float, ow: int, oh: int, max_rows: int = 7):
    """Render sleek 40-column LED Dot-Matrix + Peak-Hold FFT equalizer (Mẫu 3)."""
    total_frames = int(round(dur * FPS))
    sr = 48000
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(norm_wav),
        "-ac", "1", "-ar", str(sr), "-f", "f32le", "pipe:1",
    ])
    samples = np.frombuffer(raw, dtype=np.float32)

    n_fft = 2048
    window = np.hanning(n_fft).astype(np.float32)
    freqs = np.fft.rfftfreq(n_fft, 1.0 / sr)
    half_bars = 20
    edges = np.geomspace(55.0, 9200.0, half_bars + 1)
    band_bins = []
    for k in range(half_bars):
        idx = np.where((freqs >= edges[k]) & (freqs < edges[k + 1]))[0]
        if len(idx) == 0:
            idx = np.array([int(np.argmin(np.abs(freqs - 0.5 * (edges[k] + edges[k + 1]))))])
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
    norm = np.power(np.clip(raw_levels / ref_scale, 0.0, 1.0), 0.78)

    taper = np.array([1.0 - 0.30 * ((k / (half_bars - 1)) ** 1.65) for k in range(half_bars)], dtype=np.float32)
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
        cur = np.where(spatial > prev, prev + 0.72 * (spatial - prev), prev * 0.70 + 0.30 * spatial)
        t_sec = f / FPS
        env = 1.0
        if t_sec < 0.4:
            env = t_sec / 0.4
        elif t_sec > dur - 1.5:
            env = max(0.0, (dur - t_sec) / 1.5)
        cur_env = cur * env
        smoothed[f] = cur_env
        prev = cur
        for k in range(half_bars):
            if cur_env[k] >= peak_pos[k]:
                peak_pos[k] = cur_env[k]
                peak_hold[k] = 6
                peak_vel[k] = 0.0
            else:
                if peak_hold[k] > 0:
                    peak_hold[k] -= 1
                else:
                    peak_vel[k] += 0.011
                    peak_pos[k] = max(cur_env[k], peak_pos[k] - peak_vel[k])
        peaks[f] = peak_pos

    total_bars = half_bars * 2
    col_step = (ow - 36) / (total_bars - 1)
    x0 = 18.0
    row_step = (oh - 18) / (max_rows + 1.1)
    base_y = oh - 9.0
    dot_r = max(2.2, min(col_step * 0.30, row_step * 0.38))

    ff = subprocess.Popen([
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgba",
        "-s", f"{ow}x{oh}", "-r", str(FPS),
        "-i", "pipe:0", "-c:v", "utvideo", "-pix_fmt", "rgba",
        str(out_mov),
    ], stdin=subprocess.PIPE)

    for f in range(total_frames):
        bars = np.concatenate([smoothed[f][::-1], smoothed[f]])
        p_bars = np.concatenate([peaks[f][::-1], peaks[f]])
        t_sec = f / FPS
        env = 1.0 if (0.4 <= t_sec <= dur - 1.5) else (t_sec / 0.4 if t_sec < 0.4 else max(0.0, (dur - t_sec) / 1.5))

        glow_l = Image.new("RGBA", (ow, oh), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow_l)
        core_l = Image.new("RGBA", (ow, oh), (0, 0, 0, 0))
        cd = ImageDraw.Draw(core_l)
        if env > 0.04:
            for bi, (val, pval) in enumerate(zip(bars, p_bars)):
                cx = x0 + bi * col_step
                n_lit = max(1, int(round(val * max_rows)))
                for r in range(n_lit):
                    cy = base_y - r * row_step
                    frac = r / max_rows
                    col = (255, int(208 + 42 * frac), int(112 + 132 * frac), int((210 + 40 * frac) * env))
                    gd.ellipse([cx - dot_r - 2.5, cy - dot_r - 2.5, cx + dot_r + 2.5, cy + dot_r + 2.5],
                               fill=(255, 170, 76, int((75 + 65 * frac) * env)))
                    cd.ellipse([cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r], fill=col)
                prow = min(max_rows + 1.0, max(n_lit + 0.5, pval * max_rows + 0.8))
                py = base_y - prow * row_step
                gd.ellipse([cx - dot_r - 2.5, py - dot_r - 2.5, cx + dot_r + 2.5, py + dot_r + 2.5],
                           fill=(176, 228, 255, int(155 * env)))
                cd.ellipse([cx - dot_r, py - dot_r, cx + dot_r, py + dot_r], fill=(255, 255, 255, int(248 * env)))
        glow_l = glow_l.filter(ImageFilter.GaussianBlur(radius=3.5))
        ff.stdin.write(Image.alpha_composite(glow_l, core_l).tobytes())

    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError("Spectrum pipe failed")
    print(f"Rendered 40-col LED overlay ({ow}x{oh}, {total_frames}f): {out_mov.name}")


def build_rolling_ass(lines, dur: float, w: int, h: int, ass_out: Path, srt_out: Path,
                      font_sz: int, y_exit: int, y_active: int, y_next: int, y_enter: int,
                      margin_lr: int, show_outro: bool = False):
    header = f"""[Script Info]
Title: Nắng Hạ Bảy Phần Đường - Nấmm Music
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: OutroNote,VNF Quicksand,{int(font_sz * 0.60)},&H00FAF3E6,&H00FAF3E6,&H280A0C16,&H98000000,0,-1,0,0,100,100,1.6,0,1,1.8,2.6,5,40,40,40,1
Style: LyricRoll,Anton,{font_sz},&H0066D4FF,&H00FFFDF8,&H180B0D16,&HA8000000,0,0,0,0,100,100,0.6,0,1,3.2,4.0,5,{margin_lr},{margin_lr},40,1
Style: VectorFX,Arial,20,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    # Subtle 4px peach-gold bottom playback progress bar
    dur_ms = int(round(dur * 1000))
    events.append(
        f"Dialogue: 2,{fmt_ass(0.0)},{fmt_ass(dur)},VectorFX,,0,0,0,,"
        f"{{\\an7\\pos(0,{h - 4})\\1c&H00FFFFFF&\\1a&HD4&\\bord0\\shad0\\p1}}m 0 0 l {w} 0 l {w} 4 l 0 4{{\\p0}}"
    )
    events.append(
        f"Dialogue: 3,{fmt_ass(0.0)},{fmt_ass(dur)},VectorFX,,0,0,0,,"
        f"{{\\an7\\pos(0,{h - 4})\\1c&H0076D6FF&\\1a&H14&\\bord0\\shad0"
        f"\\clip(0,{h - 5},2,{h})\\t(0,{dur_ms},\\clip(0,{h - 5},{w},{h}))\\p1}}m 0 0 l {w} 0 l {w} 4 l 0 4{{\\p0}}"
    )

    n = len(lines)
    starts = []
    for i, item in enumerate(lines):
        st = round(max(0.0, float(item["words"][0]["s"])), 2)
        if i > 0 and st < starts[i - 1] + 0.50:
            st = round(starts[i - 1] + 0.50, 2)
        starts.append(st)

    sung_ends = [round(max(starts[i] + 0.45, float(item["words"][-1]["e"])), 2) for i, item in enumerate(lines)]
    GAP_THRESHOLD = 3.2
    ends = []
    for i in range(n):
        if i + 1 < n:
            gap = starts[i + 1] - sung_ends[i]
            ends.append(round(min(starts[i + 1] - 0.45, sung_ends[i] + 0.55), 2) if gap > GAP_THRESHOLD else starts[i + 1])
        else:
            ends.append(round(min(dur - 0.4, sung_ends[i] + 0.8), 2))

    cx = w // 2
    WAIT_SCALE = 68
    EXIT_SCALE = 84
    WAIT_ALPHA = "&H5A&"
    TRANS_MS = 230
    EXIT_SEC = 0.28
    LEAD = 1.35

    srt_entries = []
    for i, item in enumerate(lines):
        is_hook = bool(item["is_hook"])
        words = item["words"]
        plain = item["text"]
        st, en = starts[i], ends[i]

        kf_parts = []
        for wi, wd in enumerate(words):
            ws = max(st, float(wd["s"]))
            we = max(ws + 0.05, float(wd["e"]))
            if wi + 1 < len(words):
                nxt_s = max(we, float(words[wi + 1]["s"]))
                dur_cs = max(5, int(round((nxt_s - ws) * 100)))
            else:
                dur_cs = max(12, int(round((min(en, we + 0.14) - ws) * 100)))
            sep = " " if wi < len(words) - 1 else ""
            kf_parts.append(f"{{\\kf{dur_cs}}}{wd['w']}{sep}")
        karaoke_str = "".join(kf_parts)

        active_sc = 104 if is_hook else 100
        gold_col = "&H0062CCFF&" if is_hook else "&H0078DEFF&"
        white_col = "&H00FFFDF8&"

        prev_show = max(0.0, round(st - LEAD, 2)) if (i == 0 or (st - sung_ends[i - 1]) > GAP_THRESHOLD) else starts[i - 1]
        events.append(
            f"Dialogue: 3,{fmt_ass(prev_show)},{fmt_ass(st)},LyricRoll,,0,0,0,,"
            f"{{\\an5\\move({cx},{y_enter},{cx},{y_next},0,{TRANS_MS})\\1c{white_col}\\fscx{WAIT_SCALE}\\fscy{WAIT_SCALE}"
            f"\\alpha&HFF&\\t(0,{TRANS_MS},0.65,\\alpha{WAIT_ALPHA})}}{plain}"
        )
        events.append(
            f"Dialogue: 4,{fmt_ass(st)},{fmt_ass(en)},LyricRoll,,0,0,0,,"
            f"{{\\an5\\move({cx},{y_next},{cx},{y_active},0,{TRANS_MS})\\1c{gold_col}\\2c{white_col}"
            f"\\fscx{WAIT_SCALE}\\fscy{WAIT_SCALE}\\t(0,{TRANS_MS},0.65,\\fscx{active_sc}\\fscy{active_sc})"
            f"\\alpha{WAIT_ALPHA}\\t(0,{int(TRANS_MS * 0.85)},\\alpha&H00&)}}{karaoke_str}"
        )
        exit_end = min(dur - 0.05, en + EXIT_SEC)
        exit_ms = max(70, int(round((exit_end - en) * 1000)))
        events.append(
            f"Dialogue: 3,{fmt_ass(en)},{fmt_ass(exit_end)},LyricRoll,,0,0,0,,"
            f"{{\\an5\\move({cx},{y_active},{cx},{y_exit},0,{exit_ms})\\1c{gold_col}\\fscx{active_sc}\\fscy{active_sc}"
            f"\\alpha&H00&\\t(0,{exit_ms},0.75,\\fscx{EXIT_SCALE}\\fscy{EXIT_SCALE}\\alpha&HFF&)}}{plain}"
        )
        srt_entries.append(f"{i + 1}\n{fmt_srt(st)} --> {fmt_srt(en)}\n{plain}\n")

    if show_outro:
        # Subtle guitar-solo indicator & closing credit
        events.append(
            f"Dialogue: 4,{fmt_ass(123.5)},{fmt_ass(133.5)},OutroNote,,0,0,0,,"
            f"{{\\an5\\pos({cx},{y_active + 10})\\fad(700,700)}}♪  Solo Guitar  ♪"
        )
        events.append(
            f"Dialogue: 4,{fmt_ass(162.8)},{fmt_ass(167.4)},OutroNote,,0,0,0,,"
            f"{{\\an5\\move({cx},{y_active + 20},{cx},{y_active},0,500)\\fad(600,800)}}"
            f"Nắng Hạ Bảy Phần Đường  •  Nấmm"
        )

    ass_out.write_text(header + "\n".join(events) + "\n", encoding="utf-8-sig")
    srt_out.write_text("\n".join(srt_entries), encoding="utf-8")
    print(f"Wrote {ass_out.name} ({n} rolling lines) & {srt_out.name}")


def render_thumbnails():
    # 16:9 YouTube Thumbnail: clip07.mp4 t=0.5s (couple riding bike on sunlit avenue, open left space)
    tmp_16 = PROJ / "_tmp_th16.png"
    run([
        "ffmpeg", "-y", "-v", "error", "-ss", "0.5", "-i", str(CLIPS_DIR / "clip07.mp4"),
        "-frames:v", "1", "-vf", "delogo=x=1696:y=856:w=84:h=84,crop=1728:972:96:54,scale=1920:1080:flags=lanczos",
        str(tmp_16),
    ])
    im = Image.open(tmp_16).convert("RGB")
    im = ImageEnhance.Contrast(im).enhance(1.07)
    im = ImageEnhance.Color(im).enhance(1.10)
    im = im.convert("RGBA")
    left_s = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    ld = ImageDraw.Draw(left_s)
    for x in range(880):
        r = 1.0 - x / 880
        ld.line([(x, 0), (x, 1080)], fill=(10, 14, 24, int(132 * (r ** 1.35))))
    bot_s = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bot_s)
    for y in range(800, 1080):
        r = (y - 800) / 280
        bd.line([(0, y), (1920, y)], fill=(10, 12, 22, int(172 * (r ** 1.25))))
    im = Image.alpha_composite(Image.alpha_composite(im, left_s), bot_s)
    ov16_p = PROJ / "_tmp_th16_ov.png"
    ov16 = make_hero_title_png(1920, 1080, cx=470, y_top=175, scale=0.98, out_png=ov16_p,
                               eyebrow="OFFICIAL MV",
                               hook_text="\u201cMở ra mùa hè ngọt đúng bảy phần đường...\u201d", hook_y=948,
                               include_eq=True)
    Image.alpha_composite(im, ov16).convert("RGB").save(THUMB_16X9, quality=96)
    tmp_16.unlink(missing_ok=True); ov16_p.unlink(missing_ok=True)
    print("Saved 16:9 thumbnail:", THUMB_16X9.name)

    # 9:16 TikTok Thumbnail: clip05.mp4 t=11.0s (couple holding hands facing turquoise ocean, clean open sky for title)
    tmp_9 = PROJ / "_tmp_th9.png"
    run([
        "ffmpeg", "-y", "-v", "error", "-ss", "11.0", "-i", str(CLIPS_DIR / "clip05.mp4"),
        "-frames:v", "1", "-vf", "delogo=x=1696:y=856:w=84:h=84,crop=1728:972:96:54,scale=1920:1080:flags=lanczos,crop=608:1080:656:0,scale=1080:1920:flags=lanczos",
        str(tmp_9),
    ])
    im9 = Image.open(tmp_9).convert("RGB")
    im9 = ImageEnhance.Contrast(im9).enhance(1.07)
    im9 = ImageEnhance.Color(im9).enhance(1.10)
    im9 = im9.convert("RGBA")
    top_s9 = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    td = ImageDraw.Draw(top_s9)
    for y in range(620):
        r = 1.0 - y / 620
        td.line([(0, y), (1080, y)], fill=(8, 18, 38, int(120 * (r ** 1.35))))
    bot_s9 = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    bd9 = ImageDraw.Draw(bot_s9)
    for y in range(1400, 1920):
        r = (y - 1400) / 520
        bd9.line([(0, y), (1080, y)], fill=(8, 12, 24, int(188 * (r ** 1.25))))
    im9 = Image.alpha_composite(Image.alpha_composite(im9, top_s9), bot_s9)
    ov9_p = PROJ / "_tmp_th9_ov.png"
    ov9 = make_hero_title_png(1080, 1920, cx=540, y_top=145, scale=0.86, out_png=ov9_p,
                              eyebrow="NẤMM MUSIC",
                              hook_text="\u201cMở ra mùa hè ngọt đúng bảy phần đường...\u201d", hook_y=1590,
                              include_eq=True)
    Image.alpha_composite(im9, ov9).convert("RGB").save(THUMB_9X16, quality=96)
    tmp_9.unlink(missing_ok=True); ov9_p.unlink(missing_ok=True)
    print("Saved 9:16 thumbnail:", THUMB_9X16.name)


def make_qa_grid(mp4: Path, stamps, out_jpg: Path, tw: int, th: int, cols: int):
    rows = math.ceil(len(stamps) / cols)
    grid = Image.new("RGB", (tw * cols, th * rows), (0, 0, 0))
    d = ImageDraw.Draw(grid)
    for idx, ts in enumerate(stamps):
        tmp = PROJ / f"_tmp_qa_{idx}.jpg"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(mp4), "-frames:v", "1", "-q:v", "2", str(tmp)])
        im = Image.open(tmp).resize((tw, th), Image.Resampling.LANCZOS)
        tmp.unlink(missing_ok=True)
        x, y = (idx % cols) * tw, (idx // cols) * th
        grid.paste(im, (x, y))
        d.rectangle([x + 4, y + 4, x + 90, y + 28], fill=(0, 0, 0))
        d.text((x + 10, y + 8), f"{ts:.1f}s", fill=(255, 255, 0))
    grid.save(out_jpg, quality=92)
    print("Saved QA grid:", out_jpg.name)


def main():
    stage_fonts()
    aligned = json.loads(ALIGNED_JSON.read_text(encoding="utf-8"))
    dur = float(aligned["duration"])

    clean_16 = PROJ / "_tmp_clean_video_16x9.mp4"
    wav_full = PROJ / "_tmp_full_norm.wav"
    wav_tt = PROJ / "_tmp_tt_norm.wav"
    scrim_16 = PROJ / "_tmp_scrim_16.png"
    scrim_9 = PROJ / "_tmp_scrim_9.png"
    title_16 = PROJ / "_tmp_title_16.png"
    title_9 = PROJ / "_tmp_title_9.png"
    corner_16 = PROJ / "_tmp_corner_16.png"
    spec_16 = PROJ / "_tmp_spec_16.mkv"
    spec_9 = PROJ / "_tmp_spec_9.mkv"

    assemble_clean_master_16x9(clean_16)
    normalize_audio_2pass(AUDIO_SRC, wav_full, fade_in=0.1, fade_out=1.2)
    normalize_audio_2pass(AUDIO_SRC, wav_tt, start=TT_OFFSET, dur=TT_DUR, fade_in=0.25, fade_out=1.6)

    # ---------- 16:9 OFFICIAL FULL MV ----------
    make_scrim_png(1920, 1080, 0.0, 0, 0.78, 178, scrim_16)
    make_hero_title_png(1920, 1080, cx=470, y_top=220, scale=0.92, out_png=title_16, eyebrow="OFFICIAL MV")
    make_brand_corner_png(1920, 1080, corner_16)
    render_spectrum_overlay(wav_full, spec_16, dur, ow=480, oh=58, max_rows=6)
    build_rolling_ass(
        aligned["lines"], dur, 1920, 1080, ASS_16X9, SRT_16X9,
        font_sz=54, y_exit=858, y_active=916, y_next=974, y_enter=1022,
        margin_lr=80, show_outro=True,
    )

    ass16_esc = str(ASS_16X9).replace("\\", "/").replace(":", "\\:")
    fonts_esc = str(LOCAL_FONTS).replace("\\", "/").replace(":", "\\:")
    fc16 = (
        f"[0:v]trim=duration={dur:.3f},setpts=PTS-STARTPTS[v];"
        f"[1:v]format=rgba[sc];"
        f"[2:v]format=rgba,fade=t=in:st=0.50:d=0.65:alpha=1,fade=t=out:st=7.55:d=0.80:alpha=1[tt];"
        f"[3:v]format=rgba,fade=t=in:st=8.60:d=0.60:alpha=1,fade=t=out:st={dur - 1.5:.2f}:d=1.0:alpha=1[cr];"
        f"[4:v]setpts=PTS-STARTPTS[sp];"
        f"[v][sc]overlay=0:0[v1];"
        f"[v1][tt]overlay=0:0:enable='between(t,0.4,8.5)'[v2];"
        f"[v2][cr]overlay=0:0:enable='between(t,8.5,{dur - 0.3:.2f})'[v3];"
        f"[v3][sp]overlay=720:1012:shortest=1,"
        f"subtitles='{ass16_esc}':fontsdir='{fonts_esc}',"
        f"fade=t=in:st=0:d=0.45,fade=t=out:st={dur - 1.1:.2f}:d=1.10,"
        f"format=yuv420p[vout]"
    )
    print("Encoding final 16:9 Official MV...")
    run([
        "ffmpeg", "-y", "-v", "warning",
        "-i", str(clean_16),
        "-loop", "1", "-framerate", str(FPS), "-i", str(scrim_16),
        "-loop", "1", "-framerate", str(FPS), "-i", str(title_16),
        "-loop", "1", "-framerate", str(FPS), "-i", str(corner_16),
        "-i", str(spec_16),
        "-i", str(wav_full),
        "-filter_complex", fc16,
        "-map", "[vout]", "-map", "5:a",
        "-c:v", "libx264", "-crf", "18", "-preset", "medium",
        "-pix_fmt", "yuv420p", "-colorspace", "bt709",
        "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-t", f"{dur:.3f}", "-movflags", "+faststart",
        str(OUT_16X9),
    ])
    print("Done 16:9:", OUT_16X9.name)

    # ---------- 9:16 TIKTOK / SHORTS HIGHLIGHT ----------
    tt_lines = []
    for item in aligned["lines"]:
        ws = [
            {"w": wd["w"], "s": round(wd["s"] - TT_OFFSET, 3), "e": round(wd["e"] - TT_OFFSET, 3)}
            for wd in item["words"]
            if wd["e"] > TT_OFFSET + 0.05 and wd["s"] < TT_OFFSET + TT_DUR - 0.15
        ]
        if len(ws) >= max(1, len(item["words"]) // 2):
            tt_lines.append({"text": item["text"], "is_hook": item["is_hook"], "words": ws})

    make_scrim_png(1080, 1920, 0.27, 130, 0.70, 195, scrim_9)
    make_hero_title_png(1080, 1920, cx=540, y_top=126, scale=0.80, out_png=title_9, eyebrow="NẤMM MUSIC")
    render_spectrum_overlay(wav_tt, spec_9, TT_DUR, ow=540, oh=76, max_rows=7)
    build_rolling_ass(
        tt_lines, TT_DUR, 1080, 1920, ASS_9X16, SRT_9X16,
        font_sz=54, y_exit=1445, y_active=1510, y_next=1575, y_enter=1630,
        margin_lr=56, show_outro=False,
    )

    ass9_esc = str(ASS_9X16).replace("\\", "/").replace(":", "\\:")
    fc9 = (
        f"[0:v]trim=start={TT_OFFSET:.3f}:duration={TT_DUR:.3f},setpts=PTS-STARTPTS,"
        f"crop=608:1080:656:0,scale=1080:1920:flags=lanczos[v];"
        f"[1:v]format=rgba[sc];"
        f"[2:v]format=rgba,fade=t=in:st=0.20:d=0.45:alpha=1,fade=t=out:st={TT_DUR - 1.4:.2f}:d=1.0:alpha=1[tt];"
        f"[3:v]setpts=PTS-STARTPTS[sp];"
        f"[v][sc]overlay=0:0[v1];"
        f"[v1][tt]overlay=0:0[v2];"
        f"[v2][sp]overlay=270:1665:shortest=1,"
        f"subtitles='{ass9_esc}':fontsdir='{fonts_esc}',"
        f"fade=t=in:st=0:d=0.25,fade=t=out:st={TT_DUR - 1.0:.2f}:d=1.0,"
        f"format=yuv420p[vout]"
    )
    print("Encoding final 9:16 TikTok / Shorts highlight...")
    run([
        "ffmpeg", "-y", "-v", "warning",
        "-i", str(clean_16),
        "-loop", "1", "-framerate", str(FPS), "-i", str(scrim_9),
        "-loop", "1", "-framerate", str(FPS), "-i", str(title_9),
        "-i", str(spec_9),
        "-i", str(wav_tt),
        "-filter_complex", fc9,
        "-map", "[vout]", "-map", "4:a",
        "-c:v", "libx264", "-crf", "18", "-preset", "medium",
        "-pix_fmt", "yuv420p", "-colorspace", "bt709",
        "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-t", f"{TT_DUR:.3f}", "-movflags", "+faststart",
        str(OUT_9X16),
    ])
    print("Done 9:16:", OUT_9X16.name)

    render_thumbnails()

    # QA grids
    make_qa_grid(OUT_16X9, [3.5, 16.0, 29.5, 48.1, 56.0, 74.0, 96.0, 128.0, 171.0], QA_16X9, 640, 360, 3)
    make_qa_grid(OUT_9X16, [0.7, 6.0, 18.0, 33.0, 44.5, 53.0], QA_9X16, 360, 640, 3)

    # Clean intermediates
    for tmp in (clean_16, wav_full, wav_tt, scrim_16, scrim_9, title_16, title_9, corner_16, spec_16, spec_9):
        tmp.unlink(missing_ok=True)
    print("Cleaned temporary files. BUILD COMPLETE!")


if __name__ == "__main__":
    main()
