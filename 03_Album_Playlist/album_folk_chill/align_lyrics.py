# -*- coding: utf-8 -*-
"""Transcribe all 6 tracks with faster-whisper (Vietnamese, small CPU int8)
using center-focused vocal-bandpass WAVs and monotonically force-align exact
clean Vietnamese lyrics WITH per-word timestamps for accurate karaoke sweeps.
"""
import json
import os
import re
import subprocess
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

from faster_whisper import WhisperModel
from lyrics_data import SONGS

PROJ = Path(__file__).resolve().parent


def get_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def strip_accents(text: str) -> str:
    text = text.replace("đ", "d").replace("Đ", "D")
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def tokenize(text: str):
    clean = strip_accents(text).lower()
    return re.findall(r"[a-z0-9]+", clean)


def word_sim(a: str, b: str) -> float:
    if a == b:
        return 1.0
    return SequenceMatcher(None, a, b).ratio()


def align_lines_to_whisper(lines, whisper_words, duration):
    ref_tokens = []
    line_ranges = []
    for li, (text, is_chorus) in enumerate(lines):
        toks = tokenize(text)
        start_idx = len(ref_tokens)
        for tk in toks:
            ref_tokens.append((li, tk))
        line_ranges.append((start_idx, len(ref_tokens)))

    hyp_tokens = []
    for w in whisper_words:
        toks = tokenize(w["word"])
        if not toks:
            continue
        w_start = float(w["start"])
        w_end = max(w_start + 0.05, float(w["end"]))
        step = (w_end - w_start) / len(toks)
        for k, tk in enumerate(toks):
            hyp_tokens.append((tk, w_start + k * step, w_start + (k + 1) * step))

    N = len(ref_tokens)
    M = len(hyp_tokens)
    if N == 0:
        return [], 0.0

    if M < 10:
        step = max(2.0, (duration - 16.0) / max(1, len(lines)))
        out = []
        for li, (text, is_chorus) in enumerate(lines):
            st = 8.0 + li * step
            en = min(duration - 2.0, st + step - 0.15)
            out.append({"text": text, "is_chorus": is_chorus, "start": round(st, 2), "end": round(en, 2), "matched": False, "words": []})
        return out, 0.0

    dp = [[0.0] * (M + 1) for _ in range(N + 1)]
    bt = [[0] * (M + 1) for _ in range(N + 1)]
    gap_ref = -0.35
    gap_hyp = -0.18

    for i in range(1, N + 1):
        dp[i][0] = i * gap_ref
        bt[i][0] = 2
    for j in range(1, M + 1):
        dp[0][j] = j * gap_hyp
        bt[0][j] = 3

    ref_words = [t[1] for t in ref_tokens]
    hyp_words = [t[0] for t in hyp_tokens]

    for i in range(1, N + 1):
        rw = ref_words[i - 1]
        dp_i = dp[i]
        dp_prev = dp[i - 1]
        bt_i = bt[i]
        for j in range(1, M + 1):
            hw = hyp_words[j - 1]
            if rw == hw:
                sc = 1.6
            elif rw[0] == hw[0] and len(rw) > 1 and len(hw) > 1 and rw[:2] == hw[:2]:
                sc = 0.75
            else:
                sim = word_sim(rw, hw)
                sc = 1.2 * sim if sim >= 0.65 else -0.45

            v_diag = dp_prev[j - 1] + sc
            v_up = dp_prev[j] + gap_ref
            v_left = dp_i[j - 1] + gap_hyp
            if v_diag >= v_up and v_diag >= v_left:
                dp_i[j] = v_diag
                bt_i[j] = 1
            elif v_up >= v_left:
                dp_i[j] = v_up
                bt_i[j] = 2
            else:
                dp_i[j] = v_left
                bt_i[j] = 3

    ref_to_hyp = [None] * N
    i, j = N, M
    while i > 0 and j > 0:
        move = bt[i][j]
        if move == 1:
            if word_sim(ref_words[i - 1], hyp_words[j - 1]) >= 0.55:
                ref_to_hyp[i - 1] = j - 1
            i -= 1
            j -= 1
        elif move == 2:
            i -= 1
        else:
            j -= 1

    line_times = []
    line_word_hits = []
    matched_lines = 0
    for li, (s_idx, e_idx) in enumerate(line_ranges):
        hits = []
        for idx in range(s_idx, e_idx):
            hj = ref_to_hyp[idx]
            if hj is not None:
                hits.append((idx - s_idx, hj, hyp_tokens[hj][1], hyp_tokens[hj][2]))
        line_word_hits.append(hits)

        tok_count = max(1, e_idx - s_idx)
        if len(hits) >= 2 or (tok_count <= 4 and len(hits) >= 1):
            matched_lines += 1
            first_pos, _, first_t, _ = hits[0]
            last_pos, _, _, last_t = hits[-1]
            avg_syll = 0.36
            if len(hits) >= 2 and last_pos > first_pos:
                avg_syll = max(0.20, min(0.68, (last_t - first_t) / (last_pos - first_pos)))
            st = max(0.0, first_t - first_pos * avg_syll)
            en = min(duration - 0.5, last_t + (tok_count - 1 - last_pos) * avg_syll + 0.22)
            if en - st > 12.0:
                mid = hits[len(hits) // 2][2]
                st = max(0.0, mid - tok_count * 0.20)
                en = min(duration - 0.5, st + max(2.4, tok_count * 0.40))
            line_times.append([st, en, True])
        else:
            line_times.append([None, None, False])

    L = len(lines)
    for li in range(L):
        if line_times[li][0] is not None:
            continue
        prev_i = li - 1
        while prev_i >= 0 and line_times[prev_i][0] is None:
            prev_i -= 1
        next_i = li + 1
        while next_i < L and line_times[next_i][0] is None:
            next_i += 1
        prev_t = line_times[prev_i][1] if prev_i >= 0 else max(4.0, (hyp_tokens[0][1] if hyp_tokens else 6.0))
        next_t = line_times[next_i][0] if next_i < L else min(duration - 3.0, (hyp_tokens[-1][2] if hyp_tokens else duration - 4.0))
        gap_count = next_i - prev_i - 1
        pos_in_gap = li - prev_i - 1
        avail = max(1.8 * gap_count, next_t - prev_t)
        slot = min(5.2, avail / max(1, gap_count))
        st = prev_t + pos_in_gap * slot + 0.08
        en = st + max(1.6, slot - 0.14)
        line_times[li] = [st, en, False]

    results = []
    for li, (text, is_chorus) in enumerate(lines):
        st, en, is_matched = line_times[li]
        if li > 0:
            prev_end = results[li - 1]["end"]
            if st < prev_end + 0.04:
                st = prev_end + 0.04
        if en < st + 1.3:
            en = st + 1.3
        if en - st > 10.5:
            en = st + 10.5
        if li + 1 < L and line_times[li + 1][0] is not None:
            nxt_st = line_times[li + 1][0]
            if en > nxt_st - 0.04 and nxt_st - st >= 1.2:
                en = nxt_st - 0.04
        en = min(duration - 0.4, en)
        st = min(st, max(0.0, en - 0.9))

        # Build monotonic per-word timestamps matching display words cleanly
        disp_words = text.split()
        hits = line_word_hits[li]
        hit_map = {pos: (hs, he) for pos, _, hs, he in hits}
        nw = len(disp_words)
        w_out = []
        if nw > 0:
            anchors = [(k, hit_map[k][0], hit_map[k][1]) for k in range(nw) if k in hit_map]
            # Anchor start/end within [st, en]
            raw_ws = [None] * nw
            raw_we = [None] * nw
            for k, hs, he in anchors:
                raw_ws[k] = max(st, min(en - 0.05, hs))
                raw_we[k] = max(raw_ws[k] + 0.05, min(en, he))
            # Linearly fill gaps between anchors (or evenly if <1 anchor)
            if not anchors:
                step = (en - st) / nw
                for k in range(nw):
                    raw_ws[k] = st + k * step
                    raw_we[k] = st + (k + 1) * step
            else:
                for k in range(nw):
                    if raw_ws[k] is not None:
                        continue
                    pk = k - 1
                    while pk >= 0 and raw_ws[pk] is None:
                        pk -= 1
                    nk = k + 1
                    while nk < nw and raw_ws[nk] is None:
                        nk += 1
                    t0 = raw_we[pk] if pk >= 0 else st
                    t1 = raw_ws[nk] if nk < nw else en
                    cnt = nk - pk - 1
                    pos = k - pk - 1
                    if t1 <= t0 + 0.04 * cnt:
                        t1 = t0 + 0.06 * cnt
                    step = (t1 - t0) / cnt
                    raw_ws[k] = t0 + pos * step
                    raw_we[k] = t0 + (pos + 1) * step
            # Enforce strict monotonic inside [st, en]
            cursor = st
            for k, dw in enumerate(disp_words):
                ws = max(cursor, raw_ws[k])
                we = max(ws + 0.06, raw_we[k])
                if we > en:
                    we = en
                    if ws >= we:
                        ws = max(cursor, we - 0.06)
                w_out.append([dw, round(ws, 2), round(we, 2)])
                cursor = ws + 0.03

        results.append(
            {
                "text": text,
                "is_chorus": is_chorus,
                "start": round(st, 2),
                "end": round(en, 2),
                "matched": is_matched,
                "words": w_out,
            }
        )

    return results, matched_lines / max(1, L)


def fmt_srt_time(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h = ms // 3600000
    ms %= 3600000
    m = ms // 60000
    ms %= 60000
    s = ms // 1000
    ms %= 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def extract_vocal_wav(src_audio: Path, wav_path: Path):
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(src_audio),
            "-af", "pan=mono|c0=0.5*FL+0.5*FR,highpass=f=180,lowpass=f=4500,dynaudnorm=f=150:g=11",
            "-ar", "16000", "-ac", "1",
            str(wav_path),
        ],
        check=True,
    )


def transcribe_chunked(model: WhisperModel, vocal_wav: Path, duration: float, prompt_hint: str):
    """Chunk long songs into overlapping 50s windows (no hallucination collapse!)."""
    whisper_words = []
    raw_segments = []
    chunk_len = 42.0
    step = 40.0
    tmp_chunk = PROJ / "temp" / "_tmp_wchunk.wav"
    t = 0.0
    while t < duration - 1.0:
        end = min(duration, t + chunk_len)
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-t", f"{end - t:.2f}", "-i", str(vocal_wav), str(tmp_chunk)],
            check=True,
        )
        segs, _ = model.transcribe(
            str(tmp_chunk),
            language="vi",
            word_timestamps=True,
            vad_filter=False,
            condition_on_previous_text=False,
            no_speech_threshold=0.95,
            log_prob_threshold=-1.8,
            compression_ratio_threshold=2.8,
            initial_prompt=prompt_hint,
            beam_size=2,
        )
        for seg in segs:
            abs_st = t + seg.start
            abs_en = t + seg.end
            txt = seg.text.strip()
            # Filter out classic YouTube whisper hallucinations
            low = txt.lower()
            if any(bad in low for bad in ("subscribe", "la la school", "ghiền mì gõ", "đăng ký kênh", "hãy nhấn")):
                continue
            # Deduplicate overlap zone gently (skip words clearly past step boundary unless last chunk)
            cutoff_end = (t + step + 0.5) if (end < duration - 0.5) else duration + 1.0
            if abs_st < cutoff_end:
                raw_segments.append({"start": round(abs_st, 2), "end": round(abs_en, 2), "text": txt})
                if seg.words:
                    for w in seg.words:
                        wst = t + w.start
                        wen = t + w.end
                        if wst < cutoff_end:
                            whisper_words.append({"word": w.word, "start": round(wst, 2), "end": round(wen, 2)})
        t += step

    if tmp_chunk.exists():
        tmp_chunk.unlink()
    whisper_words.sort(key=lambda x: x["start"])
    return whisper_words, raw_segments


def main():
    only_slugs = set(os.sys.argv[1:])
    print("Loading faster-whisper 'small' model (CPU int8)...", flush=True)
    model = WhisperModel("small", device="cpu", compute_type="int8")

    summary_path = PROJ / "lyrics" / "_summary.json"
    summary_map = {}
    if summary_path.exists():
        for item in json.loads(summary_path.read_text(encoding="utf-8")):
            summary_map[item["slug"]] = item

    for song in SONGS:
        if only_slugs and song["slug"] not in only_slugs:
            continue
        audio_path = PROJ / song["audio"]
        dur = get_duration(audio_path)
        vocal_wav = PROJ / "temp" / f"{song['slug']}_vocal16k.wav"
        extract_vocal_wav(audio_path, vocal_wav)
        print(f"\n[{song['index']}/6] Transcribing {song['title']} ({dur:.2f}s)...", flush=True)

        # Unique prompt hint from first 12 distinct lines
        seen = set()
        hint_lines = []
        for tx, _ in song["lines"]:
            if tx not in seen:
                seen.add(tx)
                hint_lines.append(tx)
            if len(hint_lines) >= 12:
                break
        prompt_hint = ". ".join(hint_lines)

        whisper_words, raw_segments = transcribe_chunked(model, vocal_wav, dur, prompt_hint)
        if vocal_wav.exists():
            vocal_wav.unlink()

        aligned, ratio = align_lines_to_whisper(song["lines"], whisper_words, dur)
        print(
            f"   -> Whisper words: {len(whisper_words)} | Aligned: {len(aligned)} lines | Match: {ratio*100:.1f}% "
            f"| First={aligned[0]['start']:.1f}s Last={aligned[-1]['end']:.1f}s",
            flush=True,
        )

        out_json = PROJ / "lyrics" / f"{song['slug']}.json"
        out_json.write_text(
            json.dumps(
                {
                    "song": song["title"],
                    "slug": song["slug"],
                    "duration": round(dur, 3),
                    "match_ratio": round(ratio, 3),
                    "lines": aligned,
                    "whisper_segments": raw_segments,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

        srt_lines = [
            f"{idx}\n{fmt_srt_time(item['start'])} --> {fmt_srt_time(item['end'])}\n{item['text']}\n"
            for idx, item in enumerate(aligned, 1)
        ]
        (PROJ / "lyrics" / f"{song['slug']}.srt").write_text("\n".join(srt_lines), encoding="utf-8")

        summary_map[song["slug"]] = {
            "slug": song["slug"],
            "title": song["title"],
            "duration": round(dur, 2),
            "match_ratio": round(ratio, 3),
            "lines": len(aligned),
            "first_line_s": aligned[0]["start"],
            "last_line_s": aligned[-1]["end"],
        }

    ordered_summary = [summary_map[s["slug"]] for s in SONGS if s["slug"] in summary_map]
    summary_path.write_text(json.dumps(ordered_summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\nALIGNMENT COMPLETE!", flush=True)


if __name__ == "__main__":
    main()
