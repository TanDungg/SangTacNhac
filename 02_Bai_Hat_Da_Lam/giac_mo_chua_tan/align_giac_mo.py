# -*- coding: utf-8 -*-
"""Transcribe all vocal sections of 'Giấc Mơ Chưa Tan' (03:28.03) with faster-whisper medium."""
import json
import subprocess
from pathlib import Path

from faster_whisper import WhisperModel

PROJ = Path(__file__).resolve().parent
SRC = PROJ / "Giac_Mo_Chua_Tan_Namm.mp3"

SLICES = [
    ("v1_pc1", 19.0, 56.0,
     "Em từng đến như một tia nắng dịu dàng. Làm tan biến hết nỗi buồn anh từng mang. "
     "Hạnh phúc khi xưa từng tự hào khoe khắp nơi. Giờ hóa nỗi đau giáng xuống giữa cuộc đời. "
     "Kỷ niệm năm xưa hóa nỗi đau không lối thoát. Niềm vui theo em đi hết tim anh tan nát. "
     "Biết bao đêm dài gục ngã khi vắng bóng em. Càng cố quên đi càng yêu đến điên dại thêm."),
    ("c1", 55.2, 75.8,
     "My love, xin đừng để tình yêu úa tàn. Đừng đánh thức giấc mơ anh mang. "
     "Cứ ở bên vấn vương tim này. My love, cô đơn đang nuốt lấy anh. "
     "Trái tim vỡ tan mong manh. Vẫn tham lam hơi ấm vòng tay."),
    ("v2_pc2", 90.5, 128.0,
     "Anh biết tình yêu vốn chẳng có lý do nào. Vẫn đứng nơi đây nhặt mảnh vỡ giấc chiêm bao. "
     "Bàn tay đầy xước vẫn cố giữ lấy từng ngày. Dù biết em đi chẳng còn muốn ở lại đây. "
     "Thời gian cứ trôi qua mà tim vẫn chưa lành. Bao nhiêu kỷ niệm cũ cứ xoay mãi quanh anh. "
     "Phố xá rộng thênh thang mà sao quá lạnh lùng. Chỉ ước một lần nữa được nắm tay đi chung."),
    ("c2", 127.0, 145.5,
     "My love, xin đừng để tình yêu úa tàn. Đừng đánh thức giấc mơ anh mang. "
     "Cứ ở bên vấn vương tim này. My love, cô đơn đang nuốt lấy anh. "
     "Trái tim vỡ tan mong manh. Vẫn tham lam hơi ấm vòng tay."),
    ("bridge_fc", 144.2, 192.5,
     "Liệu em có thể quay về yêu anh một lần. Ôm chặt lấy anh đừng để trái tim lạnh dần. "
     "Cứ vấn vương đi đừng quay lưng bước vội vàng. Xin đừng để cho tình yêu này hóa úa tàn. "
     "My love, xin đừng để tình yêu úa tàn. Đừng đánh thức giấc mơ anh mang. "
     "Cứ ở bên vấn vương tim này. My love, cô đơn đang nuốt lấy anh. "
     "Trái tim vỡ tan mong manh. Vẫn tham lam hơi ấm vòng tay. "
     "My love, xin đừng để tình yêu úa tàn. Giữ anh ở lại trong giấc mơ chưa kịp tan."),
]

model = WhisperModel("medium", device="cpu", compute_type="int8")
all_sections = {}

for tag, st, en, prompt in SLICES:
    wav = PROJ / f"_tmp_slice_{tag}.wav"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{st:.2f}", "-to", f"{en:.2f}",
            "-i", str(SRC),
            "-ac", "1", "-ar", "16000",
            str(wav),
        ],
        check=True,
    )
    segs, _ = model.transcribe(
        str(wav),
        language="vi",
        word_timestamps=True,
        initial_prompt=prompt,
        vad_filter=False,
    )
    words = []
    print(f"\n=== {tag} ({st:.1f}-{en:.1f}) ===")
    for seg in segs:
        sw = []
        for w in (seg.words or []):
            item = {"word": w.word.strip(), "start": round(st + w.start, 3), "end": round(st + w.end, 3)}
            words.append(item)
            sw.append(item)
        print(f"[{st + seg.start:6.2f} -> {st + seg.end:6.2f}] {seg.text.strip()}")
        if sw:
            print("  ", " | ".join(f"{x['word']}({x['start']:.2f}-{x['end']:.2f})" for x in sw))
    all_sections[tag] = words
    wav.unlink(missing_ok=True)

out = PROJ / "_full_sections_whisper.json"
out.write_text(json.dumps(all_sections, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"\nSaved all sections to {out.name}")
