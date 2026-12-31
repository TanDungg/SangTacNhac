# -*- coding: utf-8 -*-
"""Align exact verified lyrics of 'Nắng Hạ Bảy Phần Đường' (Bản 2, 176.16s) word-by-word
using faster-whisper (medium, word_timestamps=True, vad_filter=False) per section window.
Outputs _aligned_full_mv.json with monotonic, non-overlapping word timestamps."""
import json
import subprocess
from pathlib import Path
from faster_whisper import WhisperModel

PROJ = Path(__file__).resolve().parent
MP3 = PROJ / "Nang_Ha_Bay_Phan_Duong_Namm.mp3"
OUT_JSON = PROJ / "_aligned_full_mv.json"

# Exact verified lyrics of Bản 2 mapped to section windows (start, end, lang_hint, [(text, is_hook), ...])
SECTIONS = [
    ("intro_hook", 15.2, 22.4, "en", [
        ("Give me that sweet summer glow", True),
    ]),
    ("verse1", 21.8, 34.8, "vi", [
        ("Nắng sớm khẽ rơi qua tán lá màu xanh", False),
        ("Gió mát ghé ngang mang theo nụ cười anh", False),
        ("Ly trà đào thơm pha đúng bảy phần đường", False),
        ("Ngọt vừa đủ thôi mà tim đã vấn vương", False),
    ]),
    ("pre_chorus", 34.4, 49.0, "vi", [
        ("Từng nhịp chân đi ngang con phố rực vàng", False),
        ("Nhìn sang bên anh nghe tim khẽ rộn ràng", False),
        ("Đếm một hai ba ta bỏ hết âu lo", False),
        ("Để mùa hè này thật rực rỡ tự do", False),
        ("Hey! Hey!", True),
    ]),
    ("chorus1", 48.6, 61.6, "vi", [
        ("Mở ra mùa hè ngọt đúng bảy phần đường", True),
        ("Nắng lên lung linh soi ánh mắt thật thương", True),
        ("Nắm tay nhau chạy ra phía biển bao la", True),
        ("Hát vang khúc ca thanh xuân chẳng nhạt nhòa", True),
    ]),
    ("post_chorus", 61.2, 78.2, "vi", [
        ("Mở ra mùa hè, chạy về phía mặt trời!", True),
        ("Give me that sweet summer glow, oh yeah!", True),
        ("Give me that sweet summer glow, oh yeah!", True),
    ]),
    ("verse2_break", 77.8, 93.3, "vi", [
        ("Cầm chiếc máy ảnh ta lưu giữ từng giây", False),
        ("Góc phố ngập nắng hai ta chẳng rời tay", False),
        ("Vài câu trêu đùa mà má bỗng ửng hồng", False),
        ("Cả bầu trời xanh thu hết vào trong lòng", False),
        ("Một, hai, ba — nhảy lên cùng nắng hạ!", True),
    ]),
    ("chorus2", 92.8, 105.8, "vi", [
        ("Mở ra mùa hè ngọt đúng bảy phần đường", True),
        ("Nắng lên lung linh soi ánh mắt thật thương", True),
        ("Nắm tay nhau chạy ra phía biển bao la", True),
        ("Hát vang khúc ca thanh xuân chẳng nhạt nhòa", True),
    ]),
    ("final_chorus", 105.4, 122.2, "vi", [
        ("Giữ mãi khoảnh khắc rực rỡ giữa trời mây", True),
        ("Bảy phần ngọt ngào cùng ba phần ngất ngây", True),
        ("Dù mai năm tháng có trôi thật vội vàng", True),
        ("Mùa hè bên anh vẫn mãi thật dịu dàng", True),
    ]),
    ("chorus3", 135.0, 148.1, "vi", [
        ("Mở ra mùa hè ngọt đúng bảy phần đường", True),
        ("Nắng lên lung linh soi ánh mắt thật thương", True),
        ("Nắm tay nhau chạy ra phía biển bao la", True),
        ("Hát vang khúc ca thanh xuân chẳng nhạt nhòa", True),
    ]),
    ("chorus4", 147.7, 162.0, "vi", [
        ("Mở ra mùa hè ngọt đúng bảy phần đường", True),
        ("Nắng lên lung linh soi ánh mắt thật thương", True),
        ("Nắm tay nhau chạy ra phía biển bao la", True),
        ("Hát vang khúc ca thanh xuân chẳng nhạt nhòa", True),
    ]),
    ("outro_hook", 168.0, 175.8, "en", [
        ("Give me that sweet summer glow", True),
    ]),
]


def get_duration(p: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(p)
    ], text=True)
    return float(out.strip())


def map_words_to_lines(whisp_words, line_specs, win_s, win_e):
    """Map whisper detected word timings proportionally/monotonically to exact lyric words."""
    # Group whisper words into clean tokens
    toks = [w for w in whisp_words if w["e"] > w["s"] and w["e"] >= win_s - 0.1 and w["s"] <= win_e + 0.1]
    all_target_words = []
    for li, (text, is_hook) in enumerate(line_specs):
        ws = [x for x in text.split() if x != "—"]
        for wi, w in enumerate(ws):
            all_target_words.append((li, wi, w))
    # Clean display text preserves em-dash in line
    n_tok = len(toks)
    n_tgt = len(all_target_words)
    aligned_lines = [{"text": text, "is_hook": is_hook, "words": []} for text, is_hook in line_specs]

    if n_tok < max(2, n_tgt // 3):
        # Fallback: distribute evenly across window (rare, e.g., vocal chop or loud guitar)
        span = max(0.8, win_e - win_s - 0.3)
        for idx, (li, wi, w) in enumerate(all_target_words):
            s = win_s + span * (idx / n_tgt)
            e = win_s + span * ((idx + 1) / n_tgt)
            aligned_lines[li]["words"].append({"w": w, "s": round(s, 3), "e": round(e, 3)})
        return aligned_lines

    # Proportional monotonic mapping using cumulative whisper word index
    for idx, (li, wi, w) in enumerate(all_target_words):
        f_s = idx * n_tok / n_tgt
        f_e = (idx + 1) * n_tok / n_tgt
        i_s = min(n_tok - 1, int(f_s))
        i_e = min(n_tok - 1, max(i_s, int(round(f_e)) - 1))
        s = toks[i_s]["s"]
        e = toks[i_e]["e"]
        if e <= s:
            e = s + 0.12
        aligned_lines[li]["words"].append({"w": w, "s": round(s, 3), "e": round(e, 3)})
    return aligned_lines


def main():
    dur = get_duration(MP3)
    print(f"Audio duration: {dur:.2f}s")
    model = WhisperModel("medium", device="cpu", compute_type="int8")

    scratch = PROJ / "_tmp_align"
    scratch.mkdir(exist_ok=True)

    all_lines = []
    raw_dump = {}

    for name, ws, we, lang, line_specs in SECTIONS:
        clip_wav = scratch / f"{name}.wav"
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{ws:.2f}", "-t", f"{we - ws:.2f}", "-i", str(MP3),
            "-ac", "1", "-ar", "16000", str(clip_wav)
        ], check=True)
        segs, _ = model.transcribe(
            str(clip_wav),
            language=lang,
            word_timestamps=True,
            vad_filter=False,
            condition_on_previous_text=False,
            initial_prompt=" ".join(t for t, _ in line_specs),
        )
        words = []
        txt_list = []
        for s in segs:
            txt_list.append(s.text.strip())
            if s.words:
                for wd in s.words:
                    t = wd.word.strip()
                    if t:
                        words.append({"w": t, "s": round(ws + wd.start, 3), "e": round(ws + wd.end, 3)})
        print(f"\n=== {name} [{ws:.1f}-{we:.1f}] ({len(words)} whisp words) ===")
        print("  WHISP:", " ".join(txt_list))
        raw_dump[name] = words

        mapped = map_words_to_lines(words, line_specs, ws, we)
        for ml in mapped:
            s0 = ml["words"][0]["s"]
            e0 = ml["words"][-1]["e"]
            print(f"  [{s0:6.2f} -> {e0:6.2f}] ({e0-s0:4.2f}s) {'★' if ml['is_hook'] else ' '} {ml['text']}")
            all_lines.append(ml)

    # Enforce strict monotonic non-overlap across all words
    prev_t = 0.0
    for ml in all_lines:
        for wd in ml["words"]:
            if wd["s"] < prev_t:
                wd["s"] = round(prev_t, 3)
            if wd["e"] <= wd["s"] + 0.04:
                wd["e"] = round(wd["s"] + 0.08, 3)
            prev_t = wd["e"]

    data = {"duration": round(dur, 3), "lines": all_lines, "raw_whisper": raw_dump}
    OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSAVED: {OUT_JSON} ({len(all_lines)} lines)")

    # Remove temp wavs
    for f in scratch.glob("*.wav"):
        f.unlink()
    scratch.rmdir()


if __name__ == "__main__":
    main()
