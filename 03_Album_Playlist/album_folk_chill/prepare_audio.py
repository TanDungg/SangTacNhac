# -*- coding: utf-8 -*-
"""Stage & two-pass loudnorm (-15.0 LUFS, 48kHz stereo WAV) all 6 album MP3s
from C:\\Users\\admin\\Downloads\\Nhạc Suno into album_folk_chill/audio/,
plus copy required fonts into album_folk_chill/_fonts/.
"""
import json
import re
import shutil
import subprocess
from pathlib import Path

PROJ = Path(__file__).resolve().parent
SRC_DIR = Path(r"C:\Users\admin\Downloads\Nhạc Suno")
AUDIO_DIR = PROJ / "audio"
FONTS_DIR = PROJ / "_fonts"
IMAGES_DIR = PROJ / "images"
LYRICS_DIR = PROJ / "lyrics"
TEMP_DIR = PROJ / "temp"

TRACKS = [
    ("01_tim_ve", "Tìm Về (1).mp3"),
    ("02_giac_mo_trua", "Giấc mơ trưa (1).mp3"),
    ("03_beo_dat_may_troi", "Bèo dạt mây trôi.mp3"),
    ("04_que_toi", "Quê tôi.mp3"),
    ("05_nang_tho_xu_hue", "Nàng thơ xứ huế.mp3"),
    ("06_gio_danh_do_dua", "Gió Đánh Đò Đưa.mp3"),
]

FONTS = [
    Path(r"C:\Windows\Fonts\SVN-Dancing script.ttf"),
    Path(r"C:\Windows\Fonts\vnf-quicksand-bold.ttf"),
    Path(r"D:\YouTube-Studio\Voxel-Studio\Goc-Pho-Ky-La\fonts\Anton-Regular.ttf"),
]

TARGET_I = -15.0
TARGET_TP = -1.5
TARGET_LRA = 11.0


def measure_loudness(path: Path) -> dict:
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-i", str(path),
        "-af", f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}:print_format=json",
        "-f", "null", "-",
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"loudnorm pass 1 failed for {path.name}:\n{res.stdout[-1200:]}")
    m = re.search(r"\{\s*\"input_i\".*?\}", res.stdout, flags=re.S)
    if not m:
        raise RuntimeError(f"Could not parse loudnorm JSON for {path.name}:\n{res.stdout[-1200:]}")
    return json.loads(m.group(0))


def normalize_track(raw_mp3: Path, out_wav: Path):
    stats = measure_loudness(raw_mp3)
    filt = (
        f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}:"
        f"measured_I={stats['input_i']}:"
        f"measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:"
        f"measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:"
        f"linear=true:print_format=summary"
    )
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(raw_mp3),
        "-af", filt,
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
        str(out_wav),
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"loudnorm pass 2 failed for {raw_mp3.name}:\n{res.stdout}")
    dur = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(out_wav)],
        text=True,
    ).strip()
    print(f"  OK {out_wav.name} | dur={float(dur):.2f}s | in={stats['input_i']} LUFS -> target={TARGET_I} LUFS", flush=True)


def main():
    for d in (AUDIO_DIR, FONTS_DIR, IMAGES_DIR, LYRICS_DIR, TEMP_DIR):
        d.mkdir(parents=True, exist_ok=True)

    print("=== Staging fonts ===")
    for f in FONTS:
        if not f.exists():
            raise FileNotFoundError(f"Missing font: {f}")
        dst = FONTS_DIR / f.name
        shutil.copy2(f, dst)
        print(f"  OK {dst.name}")

    print("\n=== Staging & normalizing 6 audio tracks (-15.0 LUFS, 48kHz stereo) ===")
    for slug, filename in TRACKS:
        src = SRC_DIR / filename
        if not src.exists():
            raise FileNotFoundError(f"Missing source MP3: {src}")
        raw_dst = AUDIO_DIR / f"{slug}_raw.mp3"
        shutil.copy2(src, raw_dst)
        wav_dst = AUDIO_DIR / f"{slug}.wav"
        normalize_track(raw_dst, wav_dst)

    print("\nALL AUDIO & FONTS STAGED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
