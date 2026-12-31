# -*- coding: utf-8 -*-
"""Generate studio-grade ASS subtitle + Tracklist HUD + ambient particle +
continuous 3-stage rolling Anton karaoke files for all 6 album tracks,
plus combined SRT and YouTube Chapters description.
"""
import json
import random
from pathlib import Path

from lyrics_data import SONGS

PROJ = Path(__file__).resolve().parent


def fmt_ass_time(sec: float) -> str:
    cs = int(round(max(0.0, sec) * 100))
    h = cs // 360000
    cs %= 360000
    m = cs // 6000
    cs %= 6000
    s = cs // 100
    cs %= 100
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def fmt_srt_time(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h = ms // 3600000
    ms %= 3600000
    m = ms // 60000
    ms %= 60000
    s = ms // 1000
    ms %= 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def fmt_mmss(sec: float) -> str:
    total = int(round(max(0.0, sec)))
    m = total // 60
    s = total % 60
    return f"{m:02d}:{s:02d}"


def ass_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")


def build_ambient_events(mood: str, duration: float, seed: int) -> list[str]:
    rng = random.Random(seed)
    events = []

    if mood in ("fireflies", "breeze", "sunrise"):
        count = 24 if mood == "fireflies" else 16
        color = "&H007CE4FF" if mood in ("fireflies", "sunrise") else "&H00D8C8FF"
        glow = "&H8055B8FF" if mood != "breeze" else "&H80B89EFF"
        for _ in range(count):
            t = rng.uniform(0.0, 4.5)
            while t < duration - 1.0:
                life = rng.uniform(4.4, 7.6)
                en = min(duration, t + life)
                x1 = rng.randint(60, 1860)
                y1 = rng.randint(120, 790)
                dx = rng.randint(-120, 120)
                dy = rng.randint(-110, -25)
                x2 = max(30, min(1890, x1 + dx))
                y2 = max(60, min(830, y1 + dy))
                sc = rng.randint(42, 108) if mood == "fireflies" else rng.randint(36, 82)
                fade_ms = int(min(1400, (en - t) * 420))
                shape = "m 0 -7 b 4 -7 7 -4 7 0 b 7 4 4 7 0 7 b -4 7 -7 4 -7 0 b -7 -4 -4 -7 0 -7"
                events.append(
                    f"Dialogue: 0,{fmt_ass_time(t)},{fmt_ass_time(en)},Particle,,0,0,0,,"
                    f"{{\\an5\\move({x1},{y1},{x2},{y2})\\1c{color}\\3c{glow}\\bord2.4\\blur4.5"
                    f"\\alpha&H52&\\fad({fade_ms},{fade_ms})\\fscx{sc}\\fscy{sc}"
                    f"\\t(0,{int(life*500)},\\fscx{int(sc*1.32)}\\fscy{int(sc*1.32)})"
                    f"\\t({int(life*500)},{int(life*1000)},\\fscx{int(sc*0.7)}\\fscy{int(sc*0.7)})"
                    f"\\p1}}{shape}{{\\p0}}"
                )
                t = en + rng.uniform(0.3, 2.2)
    elif mood == "drizzle":
        streams = 18
        for _ in range(streams):
            t = rng.uniform(0.0, 2.0)
            while t < duration - 0.5:
                life = rng.uniform(1.5, 2.3)
                en = min(duration, t + life)
                x1 = rng.randint(120, 1920)
                y1 = rng.randint(-40, 220)
                drop_y = rng.randint(600, 860)
                x2 = x1 - int(drop_y * 0.14)
                y2 = y1 + drop_y
                length = rng.randint(24, 42)
                shape = f"m 0 0 l -3 {length} l -1 {length} l 2 0"
                events.append(
                    f"Dialogue: 0,{fmt_ass_time(t)},{fmt_ass_time(en)},Particle,,0,0,0,,"
                    f"{{\\an5\\move({x1},{y1},{x2},{y2})\\1c&H00FFEEDB&\\bord0\\blur1.2"
                    f"\\alpha&HA4&\\fad(160,220)\\p1}}{shape}{{\\p0}}"
                )
                t = en + rng.uniform(0.08, 0.55)

    return events


def build_hud_events(song: dict, duration: float) -> list[str]:
    events = []
    t0 = fmt_ass_time(0.0)
    t_end = fmt_ass_time(duration)
    accent = song["accent_ass"]

    # 1. Top-left frosted dark glass card for Tracklist (x: 46..478, y: 38..342)
    w_card, h_card = 432, 304
    card_shape = (
        f"m 16 0 l {w_card-16} 0 b {w_card-7} 0 {w_card} 7 {w_card} 16 "
        f"l {w_card} {h_card-16} b {w_card} {h_card-7} {w_card-7} {h_card} {w_card-16} {h_card} "
        f"l 16 {h_card} b 7 {h_card} 0 {h_card-7} 0 {h_card-16} "
        f"l 0 16 b 0 7 7 0 16 0"
    )
    events.append(
        f"Dialogue: 1,{t0},{t_end},HUD,,0,0,0,,"
        f"{{\\an7\\pos(46,38)\\1c&H000D0B09&\\1a&H30&\\3c&H00FFFFFF&\\3a&HC2&\\bord1.2\\shad0\\fad(700,900)\\p1}}{card_shape}{{\\p0}}"
    )

    events.append(
        f"Dialogue: 2,{t0},{t_end},HUDHeader,,0,0,0,,"
        f"{{\\an7\\pos(68,54)\\1c{accent}\\fad(700,900)}}♫  TÌM VỀ CHỐN BÌNH YÊN"
    )

    events.append(
        f"Dialogue: 2,{t0},{t_end},HUD,,0,0,0,,"
        f"{{\\an7\\pos(68,86)\\1c&H00FFFFFF&\\1a&HB0&\\bord0\\shad0\\fad(700,900)\\p1}}m 0 0 l 388 0 l 388 1 l 0 1{{\\p0}}"
    )

    y_start = 98
    row_h = 31
    for s in SONGS:
        y = y_start + (s["index"] - 1) * row_h
        is_active = s["index"] == song["index"]
        if is_active:
            txt = f"▶  {s['index']:02d}. {s['title']}  ({s['vocal_tag']})"
            events.append(
                f"Dialogue: 2,{t0},{t_end},HUDActive,,0,0,0,,"
                f"{{\\an7\\pos(66,{y})\\1c{accent}\\fad(700,900)}}{ass_escape(txt)}"
            )
        else:
            txt = f"     {s['index']:02d}. {s['title']}  ({s['vocal_tag']})"
            events.append(
                f"Dialogue: 2,{t0},{t_end},HUDDim,,0,0,0,,"
                f"{{\\an7\\pos(66,{y})\\fad(700,900)}}{ass_escape(txt)}"
            )

    bar_w = 388
    events.append(
        f"Dialogue: 2,{t0},{t_end},HUD,,0,0,0,,"
        f"{{\\an7\\pos(68,296)\\1c&H00FFFFFF&\\1a&HB0&\\bord0\\shad0\\fad(700,900)\\p1}}m 0 0 l {bar_w} 0 l {bar_w} 4 l 0 4{{\\p0}}"
    )
    dur_ms = int(round(duration * 1000))
    events.append(
        f"Dialogue: 3,{t0},{t_end},HUD,,0,0,0,,"
        f"{{\\an7\\pos(68,296)\\1c{accent}\\1a&H00&\\bord0\\shad0\\fad(700,900)"
        f"\\clip(68,294,70,302)\\t(0,{dur_ms},\\clip(68,294,{68+bar_w},302))\\p1}}m 0 0 l {bar_w} 0 l {bar_w} 4 l 0 4{{\\p0}}"
    )

    events.append(
        f"Dialogue: 2,{t0},{t_end},HUDMeta,,0,0,0,,"
        f"{{\\an7\\pos(68,308)\\fad(700,900)}}Now Playing  •  Track {song['index']:02d} / 06  •  {fmt_mmss(duration)}"
    )

    # 2. Elegant Intro Song Title Card (0.8s -> 7.2s) upper-center
    intro_st = fmt_ass_time(0.8)
    intro_en = fmt_ass_time(min(7.2, duration - 1.0))
    intro_sub = f"TRACK {song['index']:02d}  •  {song['subtitle'].upper()}"
    events.append(
        f"Dialogue: 3,{intro_st},{intro_en},IntroSub,,0,0,0,,"
        f"{{\\an5\\move(960,152,960,136,0,500)\\1c{accent}\\fad(600,900)}}{ass_escape(intro_sub)}"
    )
    events.append(
        f"Dialogue: 3,{intro_st},{intro_en},IntroTitle,,0,0,0,,"
        f"{{\\an5\\move(960,214,960,194,0,550)\\blur3\\t(0,450,\\blur0.3)\\fad(650,950)}}{ass_escape(song['title'])}"
    )
    events.append(
        f"Dialogue: 3,{intro_st},{intro_en},HUD,,0,0,0,,"
        f"{{\\an5\\pos(960,238)\\1c{accent}\\1a&H30&\\bord0\\shad0\\fad(700,900)\\p1}}m -95 0 l 95 0 l 95 2 l -95 2{{\\p0}}"
    )

    # 3. Peaceful Outro note on Track 06
    if song["index"] == 6 and duration > 14.0:
        out_st = fmt_ass_time(duration - 8.5)
        out_en = fmt_ass_time(duration - 0.8)
        events.append(
            f"Dialogue: 4,{out_st},{out_en},OutroNote,,0,0,0,,"
            f"{{\\an2\\move(960,992,960,966,0,550)\\fad(900,1200)}}Cảm ơn bạn đã lắng nghe  •  Nấmm Music"
        )

    return events


def build_karaoke_str(item: dict) -> str:
    words = item.get("words") or []
    st = float(item["start"])
    en = float(item["end"])
    if not words:
        dur_cs = max(30, int(round((en - st) * 90)))
        return f"{{\\kf{dur_cs}}}{ass_escape(item['text'])}"

    parts = []
    for wi, (wtext, ws, we) in enumerate(words):
        rel_s = max(0.0, float(ws) - st)
        rel_e = max(rel_s + 0.06, float(we) - st)
        if wi + 1 < len(words):
            next_s = max(rel_e, float(words[wi + 1][1]) - st)
            dur_cs = max(6, int(round((next_s - rel_s) * 100)))
        else:
            dur_cs = max(14, int(round((rel_e - rel_s) * 100)))
        sep = " " if wi < len(words) - 1 else ""
        parts.append(f"{{\\kf{dur_cs}}}{ass_escape(wtext)}{sep}")
    return "".join(parts)


def build_lyric_events(lines: list[dict], song: dict, duration: float) -> list[str]:
    """Continuous 3-stage rolling conveyor-belt Anton karaoke lyrics cleanly below
    the Mẫu 3 LED Dot-Matrix equalizer (y=758..874):
    Y_EXIT=902, Y_ACTIVE=958, Y_NEXT=1020, Y_ENTER=1062.
    """
    events = []
    Y_EXIT   = 902
    Y_ACTIVE = 958
    Y_NEXT   = 1020
    Y_ENTER  = 1062

    WAIT_SCALE = 68
    EXIT_SCALE = 84
    WAIT_ALPHA = "&H5E&"
    TRANS_MS   = 280
    EXIT_SEC   = 0.34

    n = len(lines)
    for i, item in enumerate(lines):
        st = float(item["start"])
        en = float(item["end"])
        plain_text = ass_escape(item["text"])
        is_chorus = bool(item.get("is_chorus", False))
        karaoke_str = build_karaoke_str(item)

        active_scale = 104 if is_chorus else 100
        gold_col = "&H0062D0FF&" if is_chorus else song["accent_ass"]
        white_col = "&H00FFFDF8&"

        # Stage 1: upcoming line preview below active (only if close to previous line)
        if i > 0:
            prev_st = float(lines[i - 1]["start"])
            prev_en = float(lines[i - 1]["end"])
            gap = st - prev_en
            if gap < 6.5:
                stage1_st = max(prev_st, st - min(6.5, max(1.4, st - prev_st)))
                stage1_tag = (
                    f"{{\\an5\\move(960,{Y_ENTER},960,{Y_NEXT},0,{TRANS_MS})"
                    f"\\1c{white_col}\\fscx{WAIT_SCALE}\\fscy{WAIT_SCALE}"
                    f"\\alpha&HFF&\\t(0,{TRANS_MS},0.65,\\alpha{WAIT_ALPHA})}}"
                )
                events.append(
                    f"Dialogue: 3,{fmt_ass_time(stage1_st)},{fmt_ass_time(st)},LyricRoll,,0,0,0,,{stage1_tag}{plain_text}"
                )
            else:
                stage1_st = None
        else:
            stage1_st = None

        # Stage 2: active karaoke line sweeping gold word-by-word
        if stage1_st is None:
            stage2_tag = (
                f"{{\\an5\\move(960,{Y_ACTIVE + 28},960,{Y_ACTIVE},0,260)"
                f"\\1c{gold_col}\\2c{white_col}"
                f"\\fscx92\\fscy92\\t(0,260,0.65,\\fscx{active_scale}\\fscy{active_scale})"
                f"\\alpha&HAA&\\t(0,220,\\alpha&H00&)}}"
            )
        else:
            stage2_tag = (
                f"{{\\an5\\move(960,{Y_NEXT},960,{Y_ACTIVE},0,{TRANS_MS})"
                f"\\1c{gold_col}\\2c{white_col}"
                f"\\fscx{WAIT_SCALE}\\fscy{WAIT_SCALE}"
                f"\\t(0,{TRANS_MS},0.65,\\fscx{active_scale}\\fscy{active_scale})"
                f"\\alpha{WAIT_ALPHA}\\t(0,{int(TRANS_MS * 0.85)},\\alpha&H00&)}}"
            )
        events.append(
            f"Dialogue: 4,{fmt_ass_time(st)},{fmt_ass_time(en)},LyricRoll,,0,0,0,,{stage2_tag}{karaoke_str}"
        )

        # Stage 3: smooth upward fade-out exit
        exit_end = min(duration - 0.3, en + EXIT_SEC)
        exit_ms = max(120, int(round((exit_end - en) * 1000)))
        stage3_tag = (
            f"{{\\an5\\move(960,{Y_ACTIVE},960,{Y_EXIT},0,{exit_ms})"
            f"\\1c{gold_col}\\fscx{active_scale}\\fscy{active_scale}\\alpha&H00&"
            f"\\t(0,{exit_ms},0.75,\\fscx{EXIT_SCALE}\\fscy{EXIT_SCALE}\\alpha&HFF&)}}"
        )
        events.append(
            f"Dialogue: 3,{fmt_ass_time(en)},{fmt_ass_time(exit_end)},LyricRoll,,0,0,0,,{stage3_tag}{plain_text}"
        )

    return events


def make_ass_header(title: str, accent: str) -> str:
    return f"""[Script Info]
Title: {title} - Tìm Về Chốn Bình Yên (Nấmm Music)
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: LyricRoll,Anton,54,{accent},&H00FFFDF8,&H180B0D18,&HA8000000,0,0,0,0,100,100,0.6,0,1,2.8,3.6,5,100,100,36,1
Style: IntroTitle,SVN-Dancing Script,86,&H00FFFDF8,&H00FFFDF8,&H30080706,&H90000000,0,0,0,0,100,100,1.2,0,1,1.6,3.4,5,40,40,40,1
Style: IntroSub,VNF Quicksand,22,{accent},&H00FFFFFF,&H38080706,&H80000000,-1,0,0,0,100,100,3.2,0,1,1.2,2.0,5,40,40,40,1
Style: OutroNote,VNF Quicksand,34,&H00FAF3E6,&H00FAF3E6,&H30080706,&H90000000,-1,0,0,0,100,100,1.2,0,1,1.4,2.6,2,80,80,50,1
Style: HUDHeader,SVN-Segoe UI,19,{accent},&H00FFFFFF,&H00080706,&H80000000,-1,0,0,0,100,100,1.1,0,1,0,1.2,7,20,20,20,1
Style: HUDActive,SVN-Segoe UI,21,{accent},&H00FFFFFF,&H00080706,&H80000000,-1,0,0,0,100,100,0.2,0,1,0,1.2,7,20,20,20,1
Style: HUDDim,SVN-Segoe UI,19,&H00D4D2CC,&H00D4D2CC,&H00080706,&H80000000,0,0,0,0,100,100,0.2,0,1,0,1.0,7,20,20,20,1
Style: HUDMeta,SVN-Segoe UI,15,&H00B5B2AA,&H00B5B2AA,&H00080706,&H80000000,0,0,0,0,100,100,0.3,0,1,0,0.8,7,20,20,20,1
Style: HUD,VNF Quicksand,20,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Particle,Arial,20,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def main():
    master_srt = []
    srt_counter = 1
    chapters = []
    offset = 0.0

    for song in SONGS:
        json_path = PROJ / "lyrics" / f"{song['slug']}.json"
        data = json.loads(json_path.read_text(encoding="utf-8"))
        duration = float(data["duration"])
        lines = data["lines"]

        chapters.append(f"{fmt_mmss(offset)} - {song['index']:02d}. {song['title']} ({song['vocal_tag']})")

        header = make_ass_header(song["title"], song["accent_ass"])
        events = []
        events.extend(build_ambient_events(song["mood"], duration, seed=2026 + song["index"] * 91))
        events.extend(build_hud_events(song, duration))
        events.extend(build_lyric_events(lines, song, duration))

        ass_path = PROJ / "lyrics" / f"{song['slug']}.ass"
        ass_path.write_text(header + "\n".join(events) + "\n", encoding="utf-8-sig")
        print(f"Wrote {ass_path.name} ({len(events)} ASS events, {duration:.2f}s)")

        for item in lines:
            st = offset + float(item["start"])
            en = offset + float(item["end"])
            master_srt.append(f"{srt_counter}\n{fmt_srt_time(st)} --> {fmt_srt_time(en)}\n{item['text']}\n")
            srt_counter += 1

        offset += duration

    (PROJ / "Tim_Ve_Chon_Binh_Yen_Full_Lyrics.srt").write_text("\n".join(master_srt), encoding="utf-8")

    yt_desc = (
        "Tìm Về Chốn Bình Yên | 6 Bản Dân Gian Đương Đại Chill (Full Lyric) — Nấmm Music\n\n"
        "Gom lại 6 giai điệu đậm chất hồn quê, bến nước, triền đê và ánh trăng — phối lại theo màu "
        "Folk Chill-R&B sạch êm, xen kẽ 3 giọng Nam ấm và 3 giọng Nữ trong trẻo để nghe thư giãn, "
        "làm việc hoặc tìm về chút bình yên mỗi tối.\n\n"
        "Danh sách bài hát (Tracklist):\n"
        + "\n".join(chapters)
        + f"\n\nTổng thời lượng: {fmt_mmss(offset)}\n"
        "Thực hiện phối khí & Lyric Video: Nấmm Music\n\n"
        "#timvechonbinhyen #dangianduongdaichill #folkchill #nhacchill #timve #giacmotrua "
        "#beodatmaytroi #quetoi #nangthoxuhue #giodanhdodua #nammmusic\n"
    )
    (PROJ / "youtube_chapters_description.txt").write_text(yt_desc, encoding="utf-8")
    print(f"\nTotal album duration: {fmt_mmss(offset)} ({offset:.2f}s)")
    print("Wrote Tim_Ve_Chon_Binh_Yen_Full_Lyrics.srt & youtube_chapters_description.txt")


if __name__ == "__main__":
    main()
