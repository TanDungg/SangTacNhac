# -*- coding: utf-8 -*-
"""Build canonical word-aligned JSON (_aligned_full_mv.json) from _full_sections_whisper.json
using normalized-token SequenceMatcher alignment with monotonic interpolation and overlap clamping."""
import difflib
import json
import re
import unicodedata
from pathlib import Path

PROJ = Path(__file__).resolve().parent
RAW = json.loads((PROJ / "_full_sections_whisper.json").read_text(encoding="utf-8"))

DURATION = 318.400

CHORUS_SPEC = [
    (True,  "Nói em nghe, anh còn thương em không?"),
    (True,  "Đừng lặng im để lòng em vỡ òa giữa đêm đông"),
    (False, "Em chẳng thể nhìn thẳng vào mắt anh lúc này"),
    (False, "Mà thốt lên câu tạm biệt sao quá đắng cay"),
    (False, "Anh hiểu lòng em, hiểu rất rõ em mà"),
    (False, "Chẳng đủ can đảm nhìn bóng anh bước thật xa"),
    (False, "Anh biết em yếu mềm chẳng giấu được đâu"),
    (True,  "Chỉ muốn chạy về ôm chặt anh như ban đầu"),
]

SPEC = {
    "v1_pc1": [
        (False, "Chẳng ngờ hai đứa chỉ đi đến đây thôi"),
        (False, "Nhìn khóe mắt anh cay, em nghẹn chẳng nên lời"),
        (False, "Cứ ngỡ ta còn cả một đời rất dài"),
        (False, "Để tập quen dần câu tạm biệt chia hai"),
        (False, "Anh đừng bận lòng phải hứa hẹn gì đâu"),
        (False, "Em khóc không chỉ vì luyến tiếc qua mau"),
        (False, "Chỉ tiếc hai ta đã cố gắng thật nhiều"),
        (False, "Sau cùng vẫn thua hai chữ không hợp nhau"),
        (False, "Có lẽ buông tay là điều tốt nhất lúc này"),
        (False, "Để cả hai thôi làm nhau tổn thương thêm từng ngày"),
        (False, "Miệng cố mỉm cười mà nước mắt cứ rơi"),
        (True,  "Phải dặn lòng bao nhiêu lần mới quên được người"),
    ],
    "c1": CHORUS_SPEC,
    "v2_pc2": [
        (False, "Anh đừng bận lòng phải an ủi làm chi"),
        (False, "Thật ra em khóc chính vì chẳng nỡ chia ly"),
        (False, "Mình từng thương nhau bằng tất cả niềm tin"),
        (False, "Vậy mà hôm nay chỉ còn lại lặng im"),
        (False, "Có lẽ buông tay là điều tốt nhất lúc này"),
        (False, "Để cả hai thôi làm nhau tổn thương thêm từng ngày"),
        (False, "Miệng cố mỉm cười mà nước mắt cứ rơi"),
        (True,  "Phải dặn lòng bao nhiêu lần mới quên được người"),
    ],
    "c2": CHORUS_SPEC,
    "bridge_fc": [
        (False, "Nếu thời gian cho hai ta quay lại từ đầu"),
        (False, "Liệu mình có nắm chặt tay đi hết thương đau?"),
        (False, "Xin lỗi vì chẳng thể nhìn mắt anh nói câu chia xa"),
        (True,  "Bởi trong tim em, anh vẫn luôn là tất cả"),
    ] + CHORUS_SPEC,
    "outro": [
        (True,  "Chỉ muốn chạy về ôm chặt anh như ban đầu..."),
    ],
}

# Exact slice-start lower bounds to prevent Whisper leading-silence drift.
SECTION_MIN_START = {
    "v1_pc1": 33.40,
    "c1": 85.20,
    "v2_pc2": 136.50,
    "c2": 169.50,
    "bridge_fc": 206.40,
    "outro": 289.40,
}
SECTION_MAX_END = {
    "v1_pc1": 84.50,
    "c1": 120.50,
    "v2_pc2": 169.20,
    "c2": 205.00,
    "bridge_fc": 261.50,
    "outro": 301.50,
}


def norm_tok(s: str) -> str:
    s = s.lower().replace("đ", "d")
    s = "".join(ch for ch in unicodedata.normalize("NFD", s) if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]", "", s)


def align_section(sec: str, items: list, raw_words: list):
    # Filter obvious out-of-range noise if needed
    min_s = SECTION_MIN_START.get(sec, 0.0)
    max_e = SECTION_MAX_END.get(sec, DURATION)
    wlist = [w for w in raw_words if w["end"] > min_s and w["start"] < max_e]
    if not wlist:
        raise RuntimeError(f"No Whisper words in section {sec}!")

    canon_tokens = []
    token_meta = []  # (line_idx, tok_idx_in_line, raw_tok)
    for li, (_, text) in enumerate(items):
        for ti, tok in enumerate(text.split()):
            canon_tokens.append(norm_tok(tok))
            token_meta.append((li, ti, tok))

    whisp_tokens = [norm_tok(w["word"]) for w in wlist]

    matcher = difflib.SequenceMatcher(None, canon_tokens, whisp_tokens, autojunk=False)
    n_c = len(canon_tokens)
    mapped_s = [None] * n_c
    mapped_e = [None] * n_c
    matched_count = 0

    for block in matcher.get_matching_blocks():
        i, j, size = block
        for k in range(size):
            ws = float(wlist[j + k]["start"])
            we = float(wlist[j + k]["end"])
            mapped_s[i + k] = ws
            mapped_e[i + k] = max(ws + 0.06, we)
            matched_count += 1

    # Also match 1-to-1 unmatched spans inside opcodes when sizes match
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "replace":
            c_len = i2 - i1
            w_len = j2 - j1
            if c_len == w_len:
                for k in range(c_len):
                    ws = float(wlist[j1 + k]["start"])
                    we = float(wlist[j1 + k]["end"])
                    mapped_s[i1 + k] = ws
                    mapped_e[i1 + k] = max(ws + 0.06, we)
            elif w_len > 0:
                span_s = float(wlist[j1]["start"])
                span_e = float(wlist[j2 - 1]["end"])
                if span_e <= span_s + 0.06 * c_len:
                    span_e = span_s + 0.06 * c_len
                step = (span_e - span_s) / c_len
                for k in range(c_len):
                    mapped_s[i1 + k] = span_s + k * step
                    mapped_e[i1 + k] = span_s + (k + 1) * step

    # Interpolate any remaining None tokens monotonically
    known = [idx for idx in range(n_c) if mapped_s[idx] is not None]
    if not known:
        raise RuntimeError(f"Alignment failed completely for {sec}")

    # Before first known
    first_k = known[0]
    if first_k > 0:
        anchor_s = mapped_s[first_k]
        start_est = max(min_s, float(wlist[0]["start"]), anchor_s - 0.30 * first_k)
        step = max(0.08, (anchor_s - start_est) / first_k)
        for idx in range(first_k):
            mapped_s[idx] = anchor_s - (first_k - idx) * step
            mapped_e[idx] = mapped_s[idx] + step

    # After last known
    last_k = known[-1]
    if last_k < n_c - 1:
        anchor_e = mapped_e[last_k]
        end_est = min(max_e, max(float(wlist[-1]["end"]), anchor_e + 0.32 * (n_c - 1 - last_k)))
        cnt = n_c - 1 - last_k
        step = max(0.10, (end_est - anchor_e) / cnt)
        for k in range(1, cnt + 1):
            mapped_s[last_k + k] = anchor_e + (k - 1) * step
            mapped_e[last_k + k] = anchor_e + k * step

    # Between known anchors
    for a, b in zip(known, known[1:]):
        if b - a > 1:
            span_s = mapped_e[a]
            span_e = mapped_s[b]
            cnt = b - a - 1
            if span_e <= span_s + 0.05 * cnt:
                mid = 0.5 * (span_s + span_e)
                span_s = max(mapped_s[a] + 0.05, mid - 0.04 * cnt)
                span_e = span_s + 0.08 * cnt
            step = (span_e - span_s) / cnt
            for k in range(1, cnt + 1):
                mapped_s[a + k] = span_s + (k - 1) * step
                mapped_e[a + k] = span_s + k * step

    # Enforce strict monotonicity & clamp leading word
    for idx in range(n_c):
        if idx == 0:
            mapped_s[idx] = max(min_s, mapped_s[idx])
        else:
            mapped_s[idx] = max(mapped_s[idx - 1] + 0.05, mapped_s[idx])
        mapped_e[idx] = max(mapped_s[idx] + 0.06, mapped_e[idx])
        if idx + 1 < n_c and mapped_e[idx] > mapped_s[idx + 1]:
            mapped_e[idx] = max(mapped_s[idx] + 0.05, mapped_s[idx + 1])

    # Assemble back into lines
    lines = []
    pos = 0
    for li, (is_hook, text) in enumerate(items):
        toks = text.split()
        words = []
        for ti, tok in enumerate(toks):
            words.append({
                "w": tok,
                "s": round(mapped_s[pos], 3),
                "e": round(mapped_e[pos], 3),
            })
            pos += 1
        lines.append({"section": sec, "is_hook": is_hook, "text": text, "words": words})

    print(f"[{sec:10s}] matched {matched_count:3d}/{n_c:3d} tokens ({100*matched_count/n_c:5.1f}%) | whisper_words={len(wlist)}")
    return lines


def main():
    all_lines = []
    for sec, items in SPEC.items():
        all_lines.extend(align_section(sec, items, RAW[sec]))

    # Cross-section overlap clamp
    for i in range(len(all_lines) - 1):
        cur_end = all_lines[i]["words"][-1]["e"]
        nxt_start = all_lines[i + 1]["words"][0]["s"]
        if cur_end > nxt_start:
            all_lines[i]["words"][-1]["e"] = round(max(all_lines[i]["words"][-1]["s"] + 0.06, nxt_start - 0.02), 3)

    payload = {
        "title": "Anh Còn Thương Em Không",
        "artist": "Nấmm",
        "duration": DURATION,
        "lines": all_lines,
    }
    out_path = PROJ / "_aligned_full_mv.json"
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"\n=== ALL {len(all_lines)} ALIGNED LINES ===")
    for i, item in enumerate(all_lines):
        s = item["words"][0]["s"]
        e = item["words"][-1]["e"]
        hook = "*" if item["is_hook"] else " "
        print(f"{i+1:2d}. {hook} [{item['section']:9s}] {s:6.2f} -> {e:6.2f} ({e-s:4.2f}s) | {item['text']}")
    print(f"\nSaved {out_path.name}")


if __name__ == "__main__":
    main()
