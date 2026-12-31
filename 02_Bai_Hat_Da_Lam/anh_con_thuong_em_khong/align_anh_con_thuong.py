# -*- coding: utf-8 -*-
"""Transcribe all 6 vocal sections of 'Anh Còn Thương Em Không' (318.400s) with faster-whisper medium."""
import json
import subprocess
from pathlib import Path

from faster_whisper import WhisperModel

PROJ = Path(__file__).resolve().parent
SRC = PROJ / "Anh_Con_Thuong_Em_Khong_Namm.mp3"

CHORUS_PROMPT = (
    "Nói em nghe, anh còn thương em không? "
    "Đừng lặng im để lòng em vỡ òa giữa đêm đông. "
    "Em chẳng thể nhìn thẳng vào mắt anh lúc này. "
    "Mà thốt lên câu tạm biệt sao quá đắng cay. "
    "Anh hiểu lòng em, hiểu rất rõ em mà. "
    "Chẳng đủ can đảm nhìn bóng anh bước thật xa. "
    "Anh biết em yếu mềm chẳng giấu được đâu. "
    "Chỉ muốn chạy về ôm chặt anh như ban đầu."
)

SLICES = [
    ("v1_pc1", 32.5, 86.0,
     "Chẳng ngờ hai đứa chỉ đi đến đây thôi. Nhìn khóe mắt anh cay, em nghẹn chẳng nên lời. "
     "Cứ ngỡ ta còn cả một đời rất dài. Để tập quen dần câu tạm biệt chia hai. "
     "Anh đừng bận lòng phải hứa hẹn gì đâu. Em khóc không chỉ vì luyến tiếc qua mau. "
     "Chỉ tiếc hai ta đã cố gắng thật nhiều. Sau cùng vẫn thua hai chữ không hợp nhau. "
     "Có lẽ buông tay là điều tốt nhất lúc này. Để cả hai thôi làm nhau tổn thương thêm từng ngày. "
     "Miệng cố mỉm cười mà nước mắt cứ rơi. Phải dặn lòng bao nhiêu lần mới quên được người."),
    ("c1", 84.0, 122.0, CHORUS_PROMPT),
    ("v2_pc2", 135.5, 170.5,
     "Anh đừng bận lòng phải an ủi làm chi. Thật ra em khóc chính vì chẳng nỡ chia ly. "
     "Mình từng thương nhau bằng tất cả niềm tin. Vậy mà hôm nay chỉ còn lại lặng im. "
     "Có lẽ buông tay là điều tốt nhất lúc này. Để cả hai thôi làm nhau tổn thương thêm từng ngày. "
     "Miệng cố mỉm cười mà nước mắt cứ rơi. Phải dặn lòng bao nhiêu lần mới quên được người."),
    ("c2", 169.0, 206.5, CHORUS_PROMPT),
    ("bridge_fc", 205.5, 263.0,
     "Nếu thời gian cho hai ta quay lại từ đầu. "
     "Liệu mình có nắm chặt tay đi hết thương đau? "
     "Xin lỗi vì chẳng thể nhìn mắt anh nói câu chia xa. "
     "Bởi trong tim em, anh vẫn luôn là tất cả. " + CHORUS_PROMPT),
    ("outro", 288.0, 303.0,
     "Chỉ muốn chạy về ôm chặt anh như ban đầu."),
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
            tok = w.word.strip()
            if not tok:
                continue
            item = {"word": tok, "start": round(st + w.start, 3), "end": round(st + w.end, 3)}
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
