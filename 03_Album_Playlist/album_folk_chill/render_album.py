# -*- coding: utf-8 -*-
"""Render full 6-track Vietnamese Folk-Chill Album at 1920x1080 @ 24fps (bt709, -15 LUFS):
- 6 bespoke 16:9 anime-painterly Vietnamese countryside artworks + smooth 36s Ken Burns loops
- Fast sprite-stamped Mẫu 3: 40-column LED Dot-Matrix champagne-gold FFT + real gravity Peak-Hold
- Subtle top-right NẤMM glowing calligraphy watermark (no box!)
- Top-left Tracklist HUD + progress bar + ambient particles + 3-stage rolling Anton karaoke lyrics
- Lossless concat into Tim_Ve_Chon_Binh_Yen_Folk_Chill_Album_1080p.mp4
- Matching YouTube 1920x1080 Thumbnail
"""
import json
import subprocess
import sys
import time
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

from lyrics_data import SONGS

PROJ = Path(__file__).resolve().parent
FONTS_DIR = PROJ / "_fonts"
TEMP_DIR = PROJ / "temp"
W, H = 1920, 1080
FPS = 24

# Mẫu 3 LED Dot-Matrix Visualizer placement (centered cleanly above rolling lyrics @ y=902..1062)
VIZ_W, VIZ_H = 780, 116
VIZ_X = (W - VIZ_W) // 2  # 570
VIZ_Y = 758               # spans y=758..874 (28px breathing gap above Y_EXIT=902)

FINAL_MP4 = PROJ / "Tim_Ve_Chon_Binh_Yen_Folk_Chill_Album_1080p.mp4"
THUMB_JPG = PROJ / "Tim_Ve_Chon_Binh_Yen_YouTube_Thumbnail_1080p.jpg"
BRAND_PNG = TEMP_DIR / "brand_overlay_1080p.png"
QA_PREVIEW = TEMP_DIR / "_qa_album_6_tracks_preview.jpg"


def run(cmd, cwd=None):
    print(">>", " ".join(str(c) for c in cmd[:12]), "...", flush=True)
    res = subprocess.run(
        cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace",
    )
    if res.returncode != 0:
        print("FFMPEG ERROR OUTPUT:\n", res.stdout[-2500:], flush=True)
        raise RuntimeError(f"Command failed with code {res.returncode}")
    return res.stdout


def detect_best_encoder():
    test_cmd = [
        "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=black:s=1920x1080:d=0.5:r=24",
        "-pix_fmt", "nv12", "-c:v", "h264_qsv", "-global_quality", "19", "-preset", "medium",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-f", "null", "-",
    ]
    res = subprocess.run(test_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if res.returncode == 0:
        print("Using Intel Quick Sync hardware encoder: h264_qsv (bt709)", flush=True)
        return "h264_qsv"
    print("Falling back to libx264 (veryfast, CRF 18, yuv420p, bt709)", flush=True)
    return "libx264"


def prepare_canvas(src_img: Path, dst_img: Path):
    """Resize/crop to 2304x1296 (1.2x of 1080p) with subtle enhancement + soft bottom scrim."""
    im = Image.open(src_img).convert("RGB")
    tw, th = 2304, 1296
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
    im = ImageEnhance.Contrast(im).enhance(1.05)
    im = ImageEnhance.Color(im).enhance(1.06)
    im = im.convert("RGBA")

    # Gentle dark vignette top-left/top-right so Tracklist HUD & NẤMM calligraphy glow cleanly
    top_scrim = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    td = ImageDraw.Draw(top_scrim)
    top_end = int(th * 0.24)
    for y in range(0, top_end):
        r = 1.0 - y / top_end
        alpha = int(78 * (r ** 1.6))
        td.line([(0, y), (tw, y)], fill=(8, 10, 18, alpha))

    # Smooth bottom gradient scrim for LED visualizer & Anton rolling karaoke
    bot_scrim = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bot_scrim)
    scrim_start = int(th * 0.56)
    for y in range(scrim_start, th):
        r = max(0.0, (y - scrim_start) / (th - scrim_start))
        alpha = int(214 * (r ** 1.42))
        bd.line([(0, y), (tw, y)], fill=(7, 8, 13, alpha))

    out = Image.alpha_composite(Image.alpha_composite(im, top_scrim), bot_scrim).convert("RGB")
    out.save(dst_img, quality=95)


def draw_tracked_right(draw, text, right_x, y, font, fill, tracking=0, shadow=False):
    chars = list(text)
    widths = [draw.textbbox((0, 0), c, font=font)[2] - draw.textbbox((0, 0), c, font=font)[0] for c in chars]
    total_w = sum(widths) + tracking * (len(chars) - 1)
    px = right_x - total_w
    for c, cw in zip(chars, widths):
        if shadow:
            draw.text((px + 1, y + 2), c, font=font, fill=(0, 0, 0, 145))
        draw.text((px, y), c, font=font, fill=fill)
        px += cw + tracking
    return total_w


def build_brand_overlay(out_png: Path):
    """Subtle top-right glowing calligraphy brand mark (zero box!)."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    td = ImageDraw.Draw(txt)

    f_script = ImageFont.truetype(str(FONTS_DIR / "SVN-Dancing script.ttf"), 48)
    f_artist = ImageFont.truetype(str(FONTS_DIR / "vnf-quicksand-bold.ttf"), 20)

    right_x = 1864
    title_str = "Tìm Về Chốn Bình Yên"
    bb = td.textbbox((0, 0), title_str, font=f_script)
    tw_script = bb[2] - bb[0]
    tx = right_x - tw_script
    ty = 34

    gd.text((tx, ty), title_str, font=f_script, fill=(255, 206, 118, 120))
    td.text((tx + 1, ty + 2), title_str, font=f_script, fill=(0, 0, 0, 150))
    td.text((tx, ty), title_str, font=f_script, fill=(255, 248, 232, 238))

    # Hairline champagne-gold divider right-aligned
    line_y = ty + 62
    line_w = 190
    gd.line([(right_x - line_w, line_y), (right_x, line_y)], fill=(255, 204, 108, 140), width=4)
    td.line([(right_x - line_w, line_y), (right_x, line_y)], fill=(255, 224, 150, 210), width=2)

    # Tracked artist name 'NẤMM'
    draw_tracked_right(gd, "NẤMM", right_x, line_y + 10, f_artist, (255, 204, 108, 120), tracking=8)
    draw_tracked_right(td, "NẤMM", right_x, line_y + 10, f_artist, (255, 232, 178, 235), tracking=8, shadow=True)

    glow = glow.filter(ImageFilter.GaussianBlur(radius=7))
    out = Image.alpha_composite(Image.alpha_composite(layer, glow), txt)
    out.save(out_png)


def make_motion_loop(canvas_img: Path, loop_mp4: Path, motion: str, encoder: str):
    """Silky-smooth 36s breathing Ken Burns loop (18s forward + 18s reverse)."""
    half_sec = 18
    frames = half_sec * FPS  # 432 frames
    p = f"(0.5-0.5*cos(PI*on/{frames}))"

    if motion == "zoom_in_right":
        z, x, y = f"1.0+0.09*{p}", f"(iw-iw/zoom)*(0.35+0.35*{p})", f"(ih-ih/zoom)*(0.45+0.10*{p})"
    elif motion == "zoom_out_left":
        z, x, y = f"1.09-0.09*{p}", f"(iw-iw/zoom)*(0.68-0.38*{p})", f"(ih-ih/zoom)*(0.52-0.08*{p})"
    elif motion == "pan_lr_zoom_in":
        z, x, y = f"1.04+0.06*{p}", f"(iw-iw/zoom)*(0.15+0.70*{p})", f"(ih-ih/zoom)*0.48"
    elif motion == "zoom_in_center":
        z, x, y = f"1.0+0.10*{p}", f"(iw-iw/zoom)*0.50", f"(ih-ih/zoom)*(0.52-0.08*{p})"
    elif motion == "pan_rl_zoom_out":
        z, x, y = f"1.09-0.05*{p}", f"(iw-iw/zoom)*(0.85-0.70*{p})", f"(ih-ih/zoom)*0.46"
    else:
        z, x, y = f"1.0+0.09*{p}", f"(iw-iw/zoom)*(0.48+0.14*{p})", f"(ih-ih/zoom)*(0.65-0.30*{p})"

    vf = (
        f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={W}x{H}:fps={FPS},"
        f"split[fwd][rev_in];[rev_in]reverse[rev];"
        f"[fwd][rev]concat=n=2:v=1:a=0,format=nv12"
    )
    if encoder == "h264_qsv":
        vcodec = ["-c:v", "h264_qsv", "-global_quality", "18", "-preset", "medium"]
    else:
        vcodec = ["-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p"]

    run(["ffmpeg", "-y", "-v", "warning", "-i", str(canvas_img), "-filter_complex", vf, *vcodec, "-an", str(loop_mp4)])


def build_led_sprites():
    """Pre-render 8 glowing champagne-gold LED dot sprites (row 0..7) + 1 glowing ice-white
    peak-hold dot sprite once at startup so per-frame NumPy stamping is blazing fast!
    """
    sp_sz = 20  # even, centered at (10,10)
    hi = sp_sz * 4
    max_rows = 8
    dot_r = 15  # in 4x supersampled space -> ~3.75px radius at 1x (crisp LED dot)

    def make_dot(core_rgba, glow_rgba, blur_r=10):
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
        a_core = int(218 + 34 * frac)
        a_glow = int(95 + 75 * frac)
        col = (255, int(214 + 36 * frac), int(112 + 128 * frac), a_core)
        glow_col = (255, 190, 74, a_glow)
        row_sprites.append(make_dot(col, glow_col, blur_r=11))

    peak_sprite = make_dot((255, 255, 255, 252), (170, 224, 255, 175), blur_r=12)
    return row_sprites, peak_sprite


def compute_led_levels(wav_path: Path, dur: float, half_bars: int = 20):
    """Exact Mẫu 3 FFT + smooth attack/decay + real gravity peak-hold physics."""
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
            tilt = 1.0 + 0.036 * k
            raw_levels[f, k] = np.sqrt(np.mean(spec[idx] ** 2)) * tilt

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
        if t_sec < 0.8:
            env = t_sec / 0.8
        elif t_sec > dur - 2.2:
            env = max(0.0, (dur - t_sec) / 2.2)
        cur_env = cur * env
        smoothed[f] = cur_env
        envs[f] = env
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
                    peak_vel[k] += 0.010
                    peak_pos[k] = max(cur_env[k], peak_pos[k] - peak_vel[k])
        peaks[f] = peak_pos

    return smoothed, peaks, envs


def stamp_sprite(canvas: np.ndarray, sprite: np.ndarray, cx: int, cy: int, env: float):
    """Fast alpha-composite a pre-rendered sprite centered at (cx, cy) onto float32 RGBA canvas."""
    sh, sw, _ = sprite.shape
    x0 = cx - sw // 2
    y0 = cy - sh // 2
    x1 = x0 + sw
    y1 = y0 + sh
    # Clip cleanly
    sx0 = max(0, -x0)
    sy0 = max(0, -y0)
    sx1 = sw - max(0, x1 - canvas.shape[1])
    sy1 = sh - max(0, y1 - canvas.shape[0])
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
    """Render single RGBA uint8 frame (VIZ_H, VIZ_W, 4) for Mẫu 3 LED Dot-Matrix."""
    canvas = np.zeros((VIZ_H, VIZ_W, 4), dtype=np.float32)
    if env <= 0.02:
        return (canvas * 255).astype(np.uint8)

    bars = np.concatenate([val_half[::-1], val_half])
    p_bars = np.concatenate([peak_half[::-1], peak_half])
    total_bars = len(bars)  # 40
    col_step = 18
    span_w = (total_bars - 1) * col_step
    x0 = (VIZ_W - span_w) // 2
    base_y = VIZ_H - 14
    row_step = 11
    max_rows = 8

    for bi, (val, pval) in enumerate(zip(bars, p_bars)):
        cx = x0 + bi * col_step
        n_lit = max(1, int(round(float(val) * max_rows))) if env > 0.05 else 0
        n_lit = min(max_rows, n_lit)
        for r in range(n_lit):
            cy = base_y - r * row_step
            stamp_sprite(canvas, row_sprites[r], cx, cy, env)
        if env > 0.05:
            peak_row = max(float(n_lit) + 0.55, float(pval) * max_rows + 0.90)
            peak_row = min(float(max_rows) + 1.0, peak_row)
            py = int(round(base_y - peak_row * row_step))
            stamp_sprite(canvas, peak_sprite, cx, py, env)

    return np.clip(canvas * 255.0, 0.0, 255.0).astype(np.uint8)


def render_song_segment(song: dict, loop_mp4: Path, out_mp4: Path, encoder: str, row_sprites, peak_sprite):
    audio_path = PROJ / song["audio"]
    ass_rel = f"lyrics/{song['slug']}.ass"
    data = json.loads((PROJ / "lyrics" / f"{song['slug']}.json").read_text(encoding="utf-8"))
    dur = float(data["duration"])
    fade_out_st = max(1.0, dur - 1.5)

    smoothed, peaks, envs = compute_led_levels(audio_path, dur, half_bars=20)
    total_frames = len(smoothed)

    fc = (
        f"[0:v]trim=duration={dur:.3f},setpts=PTS-STARTPTS[bg];"
        f"[bg][2:v]overlay=0:0:shortest=0[bg_brand];"
        f"[bg_brand][3:v]overlay={VIZ_X}:{VIZ_Y}:shortest=1,"
        f"subtitles={ass_rel}:fontsdir=_fonts,"
        f"fade=t=in:st=0:d=1.2,fade=t=out:st={fade_out_st:.3f}:d=1.5,format=nv12[vout];"
        f"[1:a]aresample=48000,afade=t=in:st=0:d=0.4,afade=t=out:st={fade_out_st:.3f}:d=1.5[aout]"
    )

    if encoder == "h264_qsv":
        vcodec = [
            "-c:v", "h264_qsv", "-global_quality", "19", "-preset", "medium", "-g", str(FPS * 2),
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        ]
    else:
        vcodec = [
            "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-g", str(FPS * 2),
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        ]

    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-stream_loop", "-1", "-i", str(loop_mp4),
        "-i", str(audio_path),
        "-loop", "1", "-framerate", str(FPS), "-i", str(BRAND_PNG),
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{VIZ_W}x{VIZ_H}", "-r", str(FPS), "-i", "pipe:0",
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "[aout]",
        *vcodec,
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-t", f"{dur:.3f}",
        "-movflags", "+faststart",
        str(out_mp4),
    ]

    proc = subprocess.Popen(cmd, cwd=str(PROJ), stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    for f in range(total_frames):
        frame = render_led_frame(smoothed[f], peaks[f], float(envs[f]), row_sprites, peak_sprite)
        try:
            proc.stdin.write(frame.tobytes())
        except BrokenPipeError:
            break
    try:
        proc.stdin.close()
    except Exception:
        pass
    err_out = proc.stderr.read().decode("utf-8", errors="replace")
    rc = proc.wait()
    if rc != 0:
        print("FFMPEG SEGMENT ERROR:\n", err_out[-2500:], flush=True)
        raise RuntimeError(f"Segment render failed for {song['slug']} (exit {rc})")


def render_preview_grid(row_sprites, peak_sprite):
    """Render 1 mid-chorus QA preview frame for all 6 tracks into a crisp 3x2 contact sheet."""
    tiles = []
    for song in SONGS:
        canvas_img = TEMP_DIR / f"{song['slug']}_canvas.jpg"
        if not canvas_img.exists():
            prepare_canvas(PROJ / song["image"], canvas_img)
        data = json.loads((PROJ / "lyrics" / f"{song['slug']}.json").read_text(encoding="utf-8"))
        dur = float(data["duration"])
        # Pick a lively chorus line
        chorus_lines = [ln for ln in data["lines"] if ln.get("is_chorus")]
        target_line = chorus_lines[min(2, len(chorus_lines) - 1)] if chorus_lines else data["lines"][min(4, len(data["lines"]) - 1)]
        sample_t = float(target_line["start"]) + 0.55 * (float(target_line["end"]) - float(target_line["start"]))
        sample_t = max(2.0, min(dur - 2.0, sample_t))

        smoothed, peaks, envs = compute_led_levels(PROJ / song["audio"], dur, half_bars=20)
        f_idx = min(len(smoothed) - 1, int(round(sample_t * FPS)))
        viz_rgba = render_led_frame(smoothed[f_idx], peaks[f_idx], max(0.92, float(envs[f_idx])), row_sprites, peak_sprite)
        viz_png = TEMP_DIR / f"_tmp_viz_{song['slug']}.png"
        Image.fromarray(viz_rgba, mode="RGBA").save(viz_png)

        # Render exact frame using FFmpeg with the real ASS file
        frame_jpg = TEMP_DIR / f"_tmp_prev_{song['slug']}.jpg"
        fc = (
            f"[0:v]scale={W}:{H}[bg];"
            f"[bg][1:v]overlay=0:0[bg2];"
            f"[bg2][2:v]overlay={VIZ_X}:{VIZ_Y},"
            f"subtitles=lyrics/{song['slug']}.ass:fontsdir=_fonts[vout]"
        )
        # Render 1s slice starting at sample_t via input seek? Better: render using setpts offset trick
        fc_shift = (
            f"[0:v]scale={W}:{H},trim=duration={sample_t+1.5:.2f},setpts=PTS-STARTPTS[bg];"
            f"[bg][1:v]overlay=0:0:shortest=1[bg2];"
            f"[bg2][2:v]overlay={VIZ_X}:{VIZ_Y}:shortest=1,"
            f"subtitles=lyrics/{song['slug']}.ass:fontsdir=_fonts,"
            f"trim=start={sample_t:.2f}:duration=0.5,setpts=PTS-STARTPTS[vout]"
        )
        run(
            [
                "ffmpeg", "-y", "-v", "warning",
                "-loop", "1", "-framerate", "4", "-i", str(canvas_img),
                "-loop", "1", "-framerate", "4", "-i", str(BRAND_PNG),
                "-loop", "1", "-framerate", "4", "-i", str(viz_png),
                "-filter_complex", fc_shift,
                "-map", "[vout]", "-frames:v", "1", "-update", "1",
                str(frame_jpg),
            ],
            cwd=str(PROJ),
        )
        tiles.append(Image.open(frame_jpg).convert("RGB").resize((960, 540), Image.Resampling.LANCZOS))

    grid = Image.new("RGB", (960 * 2, 540 * 3), (10, 10, 14))
    for i, tile in enumerate(tiles):
        grid.paste(tile, ((i % 2) * 960, (i // 2) * 540))
    grid.save(QA_PREVIEW, quality=92)
    print(f"Saved 6-track QA preview grid -> {QA_PREVIEW}", flush=True)


def render_thumbnail(row_sprites, peak_sprite):
    """Build matching 1920x1080 YouTube Thumbnail from Track 01 golden-hour artwork."""
    im = Image.open(PROJ / SONGS[0]["image"]).convert("RGB")
    src_r, dst_r = im.width / im.height, W / H
    if src_r > dst_r:
        nw = int(im.height * dst_r)
        im = im.crop(((im.width - nw) // 2, 0, (im.width + nw) // 2, im.height))
    else:
        nh = int(im.width / dst_r)
        im = im.crop((0, (im.height - nh) // 2, im.width, (im.height + nh) // 2))
    im = im.resize((W, H), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.10)
    im = ImageEnhance.Color(im).enhance(1.12)
    im = im.convert("RGBA")

    # Smooth cinematic dark vignette left/center + bottom for effortless readability
    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for y in range(H):
        r_bot = max(0.0, (y - H * 0.42) / (H * 0.58))
        alpha_b = int(175 * (r_bot ** 1.3))
        sd.line([(0, y), (W, y)], fill=(8, 9, 16, alpha_b))
    top_d = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(top_d)
    for y in range(int(H * 0.48)):
        r_t = 1.0 - y / (H * 0.48)
        td.line([(0, y), (W, y)], fill=(10, 12, 22, int(92 * (r_t ** 1.4))))
    base = Image.alpha_composite(Image.alpha_composite(im, scrim), top_d)

    # Stacked two-tone glowing title
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    txt_d = ImageDraw.Draw(txt)

    f_t1 = ImageFont.truetype(str(FONTS_DIR / "SVN-Dancing script.ttf"), 142)
    f_t2 = ImageFont.truetype(str(FONTS_DIR / "SVN-Dancing script.ttf"), 158)
    f_sub = ImageFont.truetype(str(FONTS_DIR / "vnf-quicksand-bold.ttf"), 34)
    f_pill = ImageFont.truetype(str(FONTS_DIR / "vnf-quicksand-bold.ttf"), 28)

    def draw_center(d, s, y, fnt, col, sh=False):
        bb = d.textbbox((0, 0), s, font=fnt)
        w = bb[2] - bb[0]
        x = (W - w) // 2
        if sh:
            d.text((x + 3, y + 5), s, font=fnt, fill=(0, 0, 0, 165))
        d.text((x, y), s, font=fnt, fill=col)

    def draw_tracked_center(d, s, y, fnt, col, tracking=10, sh=False):
        chars = list(s)
        ws = [d.textbbox((0, 0), c, font=fnt)[2] - d.textbbox((0, 0), c, font=fnt)[0] for c in chars]
        tw = sum(ws) + tracking * (len(chars) - 1)
        px = (W - tw) // 2
        for c, cw in zip(chars, ws):
            if sh:
                d.text((px + 2, y + 3), c, font=fnt, fill=(0, 0, 0, 170))
            d.text((px, y), c, font=fnt, fill=col)
            px += cw + tracking

    draw_center(gd, "Tìm Về", 240, f_t1, (255, 224, 160, 130))
    draw_center(txt_d, "Tìm Về", 240, f_t1, (255, 250, 240, 255), sh=True)

    draw_center(gd, "Chốn Bình Yên", 386, f_t2, (255, 192, 82, 165))
    draw_center(txt_d, "Chốn Bình Yên", 386, f_t2, (255, 220, 128, 255), sh=True)

    # Golden hairline divider
    gd.line([(W // 2 - 220, 608), (W // 2 + 220, 608)], fill=(255, 200, 96, 170), width=6)
    txt_d.line([(W // 2 - 220, 608), (W // 2 + 220, 608)], fill=(255, 226, 150, 235), width=3)

    draw_tracked_center(gd, "NẤMM  •  6 BẢN DÂN GIAN ĐƯƠNG ĐẠI CHILL", 636, f_sub, (255, 204, 108, 125), tracking=5)
    draw_tracked_center(txt_d, "NẤMM  •  6 BẢN DÂN GIAN ĐƯƠNG ĐẠI CHILL", 636, f_sub, (255, 242, 208, 252), tracking=5, sh=True)

    draw_tracked_center(txt_d, "FULL LYRIC  •  PLAYLIST 27 PHÚT", 706, f_pill, (236, 240, 248, 225), tracking=4, sh=True)

    glow = glow.filter(ImageFilter.GaussianBlur(radius=14))
    out = Image.alpha_composite(Image.alpha_composite(base, glow), txt)

    # Decorative Mẫu 3 LED Dot-Matrix Peak-Hold wave along bottom center
    t_vals = np.linspace(0.0, 1.0, 20)
    demo_v = np.clip(0.88 * np.exp(-2.8 * (t_vals ** 1.4)) + 0.16 * np.sin(t_vals * 11.0 + 0.4), 0.12, 0.92)
    demo_p = np.clip(demo_v + 0.14, 0.25, 1.0)
    viz_rgba = render_led_frame(demo_v.astype(np.float32), demo_p.astype(np.float32), 0.95, row_sprites, peak_sprite)
    viz_img = Image.fromarray(viz_rgba, mode="RGBA").resize((920, 136), Image.Resampling.LANCZOS)
    out.alpha_composite(viz_img, dest=((W - 920) // 2, 855))

    out.convert("RGB").save(THUMB_JPG, quality=94)
    print(f"Saved YouTube thumbnail -> {THUMB_JPG}", flush=True)


def main():
    preview_only = "--preview" in sys.argv
    thumb_only = "--thumb" in sys.argv
    t_start = time.time()
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    build_brand_overlay(BRAND_PNG)
    row_sprites, peak_sprite = build_led_sprites()

    if thumb_only:
        render_thumbnail(row_sprites, peak_sprite)
        return

    if preview_only:
        render_preview_grid(row_sprites, peak_sprite)
        render_thumbnail(row_sprites, peak_sprite)
        return

    encoder = detect_best_encoder()
    seg_paths = []
    for song in SONGS:
        t0 = time.time()
        print(f"\n=== [{song['index']}/6] Rendering {song['title']} ({song['vocal_tag']}) ===", flush=True)
        canvas_img = TEMP_DIR / f"{song['slug']}_canvas.jpg"
        loop_mp4 = TEMP_DIR / f"{song['slug']}_loop.mp4"
        seg_mp4 = TEMP_DIR / f"{song['slug']}_seg.mp4"

        if not canvas_img.exists():
            prepare_canvas(PROJ / song["image"], canvas_img)
        if not loop_mp4.exists():
            make_motion_loop(canvas_img, loop_mp4, song["motion"], encoder)

        render_song_segment(song, loop_mp4, seg_mp4, encoder, row_sprites, peak_sprite)
        seg_paths.append(seg_mp4)
        mb = seg_mp4.stat().st_size / (1024 * 1024)
        print(f"   -> Finished {song['title']} ({mb:.1f} MB) in {time.time() - t0:.1f}s", flush=True)

    concat_file = TEMP_DIR / "concat_list.txt"
    concat_file.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_paths) + "\n", encoding="utf-8")

    print("\n=== Concatenating all 6 segments into final master 1080p MP4 ===", flush=True)
    run([
        "ffmpeg", "-y", "-v", "warning",
        "-f", "concat", "-safe", "0",
        "-i", str(concat_file),
        "-c", "copy",
        "-movflags", "+faststart",
        str(FINAL_MP4),
    ])

    size_mb = FINAL_MP4.stat().st_size / (1024 * 1024)
    print(f"\nDONE! Created {FINAL_MP4.name} ({size_mb:.1f} MB) in {time.time() - t_start:.1f}s!", flush=True)
    if not THUMB_JPG.exists():
        render_thumbnail(row_sprites, peak_sprite)


if __name__ == "__main__":
    main()
