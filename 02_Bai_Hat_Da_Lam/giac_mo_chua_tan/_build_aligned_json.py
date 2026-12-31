# -*- coding: utf-8 -*-
"""Build canonical word-aligned JSON (_aligned_full_mv.json) from _full_sections_whisper.json
with exact Vietnamese spelling/punctuation and cleaned boundary timestamps."""
import json
from pathlib import Path

PROJ = Path(__file__).resolve().parent
RAW = json.loads((PROJ / "_full_sections_whisper.json").read_text(encoding="utf-8"))

# Canonical lines per section: (is_hook, text)
SPEC = {
    "v1_pc1": [
        (False, "Em từng đến như một tia nắng dịu dàng"),
        (False, "Làm tan biến hết nỗi buồn anh từng mang"),
        (False, "Hạnh phúc khi xưa từng tự hào khoe khắp nơi"),
        (False, "Giờ hóa nỗi đau giáng xuống giữa cuộc đời"),
        (False, "Kỷ niệm năm xưa hóa nỗi đau không lối thoát"),
        (False, "Niềm vui theo em đi hết, tim anh tan nát"),
        (False, "Biết bao đêm dài gục ngã khi vắng bóng em"),
        (True,  "Càng cố quên đi càng yêu đến điên dại thêm"),
    ],
    "c1": [
        (True,  "My love, xin đừng để tình yêu úa tàn"),
        (False, "Đừng đánh thức giấc mơ anh mang"),
        (False, "Cứ ở bên vấn vương tim này"),
        (True,  "My love, cô đơn đang nuốt lấy anh"),
        (False, "Trái tim vỡ tan mong manh"),
        (True,  "Vẫn tham lam hơi ấm vòng tay"),
    ],
    "v2_pc2": [
        (False, "Anh biết tình yêu vốn chẳng có lý do nào"),
        (False, "Vẫn đứng nơi đây nhặt mảnh vỡ giấc chiêm bao"),
        (False, "Bàn tay đầy xước vẫn cố giữ lấy từng ngày"),
        (False, "Dù biết em đi chẳng còn muốn ở lại đây"),
        (False, "Thời gian cứ trôi qua mà tim vẫn chưa lành"),
        (False, "Bao nhiêu kỷ niệm cũ cứ xoay mãi quanh anh"),
        (False, "Phố xá rộng thênh thang mà sao quá lạnh lùng"),
        (True,  "Chỉ ước một lần nữa được nắm tay đi chung"),
    ],
    "c2": [
        (True,  "My love, xin đừng để tình yêu úa tàn"),
        (False, "Đừng đánh thức giấc mơ anh mang"),
        (False, "Cứ ở bên vấn vương tim này"),
        (True,  "My love, cô đơn đang nuốt lấy anh"),
        (False, "Trái tim vỡ tan mong manh"),
        (True,  "Vẫn tham lam hơi ấm vòng tay"),
    ],
    "bridge_fc": [
        (False, "Liệu em có thể quay về yêu anh một lần"),
        (False, "Ôm chặt lấy anh, đừng để trái tim lạnh dần"),
        (False, "Cứ vấn vương đi, đừng quay lưng bước vội vàng"),
        (True,  "Xin đừng để cho tình yêu này hóa úa tàn"),
        (True,  "My love, xin đừng để tình yêu úa tàn"),
        (False, "Đừng đánh thức giấc mơ anh mang"),
        (False, "Cứ ở bên vấn vương tim này"),
        (True,  "My love, cô đơn đang nuốt lấy anh"),
        (False, "Trái tim vỡ tan mong manh"),
        (True,  "Vẫn tham lam hơi ấm vòng tay"),
        (True,  "My love, xin đừng để tình yêu úa tàn"),
        (True,  "Giữ anh ở lại trong giấc mơ chưa kịp tan..."),
    ],
}

# Minor boundary polish where Whisper grabbed leading silence on slice start
FIRST_WORD_CLAMP = {
    ("v1_pc1", 0): 19.65,
    ("v1_pc1", 4): 37.65,
    ("v2_pc2", 0): 91.25,
    ("v2_pc2", 4): 109.35,
    ("c2", 0): 127.55,
    ("bridge_fc", 0): 144.75,
    ("bridge_fc", 4): 163.05,
}

lines_out = []
for sec, items in SPEC.items():
    wlist = RAW[sec]
    expected_total = sum(len(txt.split()) for _, txt in items)
    assert len(wlist) == expected_total, f"Mismatch in {sec}: got {len(wlist)} vs {expected_total}"
    idx = 0
    for li, (is_hook, text) in enumerate(items):
        tokens = text.split()
        words = []
        for ti, tok in enumerate(tokens):
            src_w = wlist[idx]
            idx += 1
            ws = float(src_w["start"])
            we = float(src_w["end"])
            if ti == 0 and (sec, li) in FIRST_WORD_CLAMP:
                ws = max(ws, FIRST_WORD_CLAMP[(sec, li)])
            if we <= ws + 0.04:
                we = round(ws + 0.08, 3)
            words.append({"w": tok, "s": round(ws, 3), "e": round(we, 3)})
        # Polish final sustained note on the last line ("kịp tan...")
        if sec == "bridge_fc" and li == len(items) - 1:
            words[-2]["e"] = 187.38
            words[-1]["s"] = 187.38
            words[-1]["e"] = 189.60
        lines_out.append({"section": sec, "is_hook": is_hook, "text": text, "words": words})

payload = {
    "title": "Giấc Mơ Chưa Tan",
    "artist": "Nấmm",
    "duration": 208.032,
    "lines": lines_out,
}
out_path = PROJ / "_aligned_full_mv.json"
out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Wrote {out_path.name}: {len(lines_out)} canonical lines aligned cleanly!")
