#!/usr/bin/env python3
"""Build a Legends & Betrayals script from its compact source file.

  python3 SYSTEM/script-tools/build_script.py videos/52-spartacus [more folders]

Reads  <folder>/script-src.txt
Writes <folder>/script-master.md, tab-voiceover.md, tab-facecam.md
Then checks the script rules and prints one line per problem.

Source format (fields split by "|"):
  everything above the line "===" is copied to the top of the master
  SAY: name (how to say it); ...      pronunciation list
  # HEADING                           a section
  N|text|scene|sfx                    narration (voiceover tab)
  F|text|scene|sfx                    on-camera line (face-cam tab)
  V|NAME|"quote" note|shot|sfx        a real quote, spoken by the character, never by Hassan.
                                      shot starts "TALKING CLIP:" (we see them say it)
                                      or "VOICE OVER THE SCENE:"
  S|seconds|picture|sound             a silent slow shot, nobody speaks
  B|title|where                       a BIG SCENE starts (one or two per video)
  E                                   the big scene ends
  T|montage|sfx                       trailer, no narration
Marks inside a line: [S1] sources, [BEAT], and {DIRECTION} notes such as
{SAY: LOW + SLOW. Drop on "sold"} (how to say it; every F line needs one)
{PLANT: the sheath} {RETURN: the sheath} {DOT 1: the sheath} {PAYOFF 1} {BREATH: grief} {METER 3} {REMINDER} {SUB}.
"""
import re, sys, pathlib

WPM = 155            # Hassan's measured speaking pace
FINISHED_WPM = 135   # words per finished minute, pauses and trailer included

def words(t): return re.findall(r"[A-Za-z0-9À-ÿ][\w'’À-ÿ,.-]*", t)

def spoken(t):
    t = re.sub(r"\{[^}]*\}", "", t)
    t = re.sub(r"\[S\d+\]", "", t)
    return re.sub(r"\s+", " ", t).strip()

def cue(t):
    """How to say the line: {SAY: LOW + SLOW. Drop on "sold"}"""
    m = re.search(r"\{SAY: ([^}]*)\}", t)
    return m.group(1) if m else ""

LEGEND = ("**How to say it (in brackets on the line):** LOW = deeper, from the chest, not louder. SLOW = clearly slower than you normally talk. "
          "QUIET = close and soft, as if to one person. HARD = short and firm, never shouted. BRIGHT = lighter and faster. NORMAL = just talk. "
          "The bright lines matter as much as the dark ones, because the contrast is what the viewer feels. "
          "Don't hold long pauses before a twist: one breath is enough, and the edit makes the rest.  ")

def bare(t): return re.sub(r"\[[A-Z]+\]", "", spoken(t)).strip()

def parse(path):
    head, body = path.read_text(encoding="utf-8").split("\n===\n", 1)
    say, items, n, t = "", [], 0, 0
    for raw in body.splitlines():
        s = raw.strip()
        if not s: continue
        if s.startswith("SAY:"): say = s[4:].strip(); continue
        if s.startswith("# "): items.append(dict(k="H", text=s[2:])); continue
        p = [x.strip() for x in s.split("|")]
        if p[0] == "B" and len(p) == 3: items.append(dict(k="B", text=p[1], where=p[2])); continue
        if p == ["E"]: items.append(dict(k="E")); continue
        if p[0] == "S" and len(p) == 4: items.append(dict(k="S", secs=int(p[1]), scene=p[2], sfx=p[3])); continue
        want = {"N": 4, "F": 4, "V": 5, "T": 3}.get(p[0])
        if want != len(p): sys.exit(f"{path}: bad line ({len(p)} fields): {s[:90]}")
        if p[0] == "T":
            t += 1; items.append(dict(k="T", id=f"T{t}", text=p[1], sfx=p[2])); continue
        n += 1
        it = dict(k=p[0], id=f"L{n:03d}")
        if p[0] == "V": it.update(who=p[1], text=p[2], scene=p[3], sfx=p[4])
        else: it.update(text=p[1], scene=p[2], sfx=p[3])
        items.append(it)
    return head, say, items

def split_quote(t):
    m = re.match(r'("[^"]*")\s*(.*)$', t)
    if not m: sys.exit(f"VOICE line needs a quote in double quotes: {t}")
    return m.group(1), m.group(2)

def build(folder):
    folder = pathlib.Path(folder)
    head, say, items = parse(folder / "script-src.txt")
    err, lines = [], [i for i in items if i["k"] in "NFV"]
    # ---------- master ----------
    out = [head.rstrip(), "", "---"]
    for i in items:
        if i["k"] == "H": out += ["", f"## {i['text']}"]; continue
        if i["k"] == "T": out += ["", f"{i['id']} | {i['text']}", f" | SFX: {i['sfx']}"]; continue
        if i["k"] == "B": out += ["", f"### BIG SCENE: {i['text']} ({i['where']}). 8 to 10 shots of one moment, sound close, no labels, no fast cuts."]; continue
        if i["k"] == "E": out += ["", "*(big scene ends: back to normal pace)*"]; continue
        if i["k"] == "S": out += ["", f"SILENT SHOT, {i['secs']} s | {i['scene']}", f" | SFX: {i['sfx']}"]; continue
        txt = re.sub(r"\{([^}]*)\}", r"[\1]", i["text"])
        if i["k"] == "N": out += ["", f"{i['id']} | {txt}"]
        elif i["k"] == "F": out += ["", f"{i['id']} FACE | {txt} LENS"]
        else:
            q, note = split_quote(i["text"])
            out += ["", f"{i['id']} | VOICE: {i['who']} | {q} | " + re.sub(r"\{([^}]*)\}", r"[\1]", note)]
        out += [f" | SCENE: {i['scene']}", f" | SFX: {i['sfx']}"]
    (folder / "script-master.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    # ---------- counts ----------
    def q(i): return split_quote(i["text"])[0] if i["k"] == "V" else bare(i["text"])
    cnt = {k: sum(len(words(q(i))) for i in lines if i["k"] == k) for k in "NFV"}
    total = sum(cnt.values()); mins = total / FINISHED_WPM
    # ---------- voiceover tab ----------
    vo = [f"# {folder.name}: voiceover tab", "",
          f"**Read-aloud length:** about {cnt['N']/WPM:.0f} min of narration ({cnt['N']} words). Finished video: about {mins:.0f} min.  ",
          '**Before you start:** same spot, mic about 20 cm, same gain for the whole script; water between acts'
          + ("; take one real break in the middle, then re-read the last line before you go on" if cnt['N'] > 1500 else "")
          + '. After a mistake: pause, say **"again"**, and restart the sentence from its first word.  ',
          f"**Say these names like this:** {say}  ",
          "Character voices (VOICE lines) are NOT read by you: they are generated separately. Where the narration stops at an attribution, just stop.  ",
          "**[BEAT]** = one full breath of silence.  ", LEGEND, ""]
    seen_vo = []
    for i in items:
        if i["k"] == "H": vo += ["", f"### {i['text']}", ""]
        elif i["k"] == "N": vo.append(f"**{i['id']}** — " + (f"*({cue(i['text'])})* " if cue(i["text"]) else "") + f"{spoken(i['text'])}  "); seen_vo.append(i["id"])
        elif i["k"] == "V": vo.append(f"*({i['id']}: {i['who']} says this one. Don't read it.)*  ")
        elif i["k"] == "B": vo += [f"*(Big scene starts: {i['text']}. Read it slower and closer, as if you're in the room.)*  "]
        elif i["k"] == "E": vo += ["*(Big scene ends. Back to your normal pace.)*  "]
    vo = [l for j, l in enumerate(vo) if not (l.startswith("### ") and all(not x.startswith("**L") for x in vo[j+1:j+1+next((m for m, y in enumerate(vo[j+1:]) if y.startswith('### ')), len(vo))]))]
    (folder / "tab-voiceover.md").write_text("\n".join(vo) + "\n", encoding="utf-8")
    # ---------- face-cam tab ----------
    fc = [f"# {folder.name}: face-cam tab", "",
          '**Recording notes (every video):** green screen lit evenly by its own light; stand 1.5–2 m in front of it. One soft key light at about 45°, a small light behind you for a rim. Dark plain matte clothes, nothing green or shiny. Hands empty. 1 s of silence before and after each line. After a mistake: pause, say **"again"**, restart the line. **[CLAP]** = after the last word, one sharp clap with both hands in frame at chest height, then hold still for 1 second.  ',
          "**Camera:** iPhone 4K, highest bitrate setting you have, focus and exposure locked on your face (long-press on your face).  ", LEGEND, ""]
    seen_fc = []
    for i in lines:
        if i["k"] == "F": fc.append(f"**{i['id']}** *({cue(i['text'])})* — {spoken(i['text'])}  "); seen_fc.append(i["id"])
    (folder / "tab-facecam.md").write_text("\n".join(fc) + "\n", encoding="utf-8")
    # ---------- checks ----------
    lens = []
    for i in lines:
        t = q(i)
        for s in re.split(r"(?<=[.!?])[\"”]?\s+", t):
            w = len(words(s))
            if not w: continue
            if i["k"] != "V":
                lens.append(w)
                if w > 22: err.append(f"{i['id']} sentence of {w} words")
        if i["k"] == "F" and "[CLAP]" not in i["text"] and not 6 <= len(words(t)) <= 27: err.append(f"{i['id']} FACE {len(words(t))} words")
        if i["k"] == "N" and len(words(t)) > 34: err.append(f"{i['id']} line of {len(words(t))} words")
        if i["k"] == "F" and not cue(i["text"]): err.append(f"{i['id']} FACE line has no {{SAY: ...}} cue")
        if "@" in t: err.append(f"{i['id']} has @")
        if re.search(r"\b(very|really|basically|interestingly|in the end|to sum up|thanks for watching|important to note)\b", t, re.I) and i["k"] != "V":
            err.append(f"{i['id']} kill-list word: {t[:60]}")
        for f in ("scene", "sfx"):
            if not i[f]: err.append(f"{i['id']} empty {f}")
    clock, last = 0.0, 0.0
    for i in lines:
        d = len(words(q(i))) / WPM * 60
        if i["k"] == "F":
            if clock - last > 78: err.append(f"{i['id']} no face for {clock-last:.0f}s before it")
            last = clock + d
        clock += d
    if 1 - last / clock > 0 and clock - last > 78: err.append("long tail without face")
    share = cnt["F"] / total
    if not .15 <= share <= .185: err.append(f"FACE share {share:.1%}")
    whole = " ".join(i["text"] for i in lines)
    dots = sorted(set(re.findall(r"\{DOT (\d+)", whole))); pays = sorted(set(re.findall(r"PAYOFF (\d+)", whole)))
    if dots != pays: err.append(f"dots {dots} vs payoffs {pays}")
    if len(dots) < 3: err.append(f"only {len(dots)} dots")
    for tag, lo, hi in (("{SUB}", 1, 1), ("[CLAP]", 2, 2), ("{BREATH", 4, 12), ("{REMINDER", 1, 3), ("{METER", 4, 12), ("{QUESTION}", 1, 1), ("{NEAR-SILENCE}", 1, 1), ("{UNBROKEN", 1, 1), ("{ANSWER}", 1, 1)):
        c = whole.count(tag)
        if not lo <= c <= hi: err.append(f"{tag} x{c}")
    srcs = set(re.findall(r"\[S(\d+)\]", whole)); listed = set(re.findall(r"\[S(\d+)\]", head))
    if srcs - listed: err.append(f"unlisted sources {sorted(srcs-listed)}")
    if listed - srcs: err.append(f"listed but unused sources {sorted(listed-srcs)}")
    pre = next(k for k, i in enumerate(lines) if "{QUESTION}" in i["text"])
    qt = sum(len(words(q(i))) for i in lines[:pre+1]) / WPM * 60
    if qt > 42: err.append(f"central question lands at {qt:.0f}s")
    ans = next((k for k, i in enumerate(lines) if "{ANSWER}" in i["text"]), 0)
    pos = sum(len(words(q(i))) for i in lines[:ans]) / total
    if pos < .75: err.append(f"answer at {pos:.0%}")
    sub = next((k for k, i in enumerate(lines) if "{SUB}" in i["text"]), 0)
    sp = sum(len(words(q(i))) for i in lines[:sub]) / total
    if not .35 <= sp <= .66: err.append(f"subscribe at {sp:.0%}")
    if seen_vo + seen_fc and len(seen_vo) + len(seen_fc) + sum(i["k"] == "V" for i in lines) != len(lines): err.append("a line is missing from the tabs")
    if len({i["scene"] for i in lines}) < len(lines): err.append("a scene text is used twice")
    scenes, cur = [], None
    for i in items:
        if i["k"] == "B": cur = 0.0; scenes.append(0.0)
        elif i["k"] == "E": cur = None
        elif cur is not None: scenes[-1] += i["secs"] if i["k"] == "S" else len(words(q(i))) / 125 * 60 + 1.2 if i["k"] in "NFV" else 0
    if not 1 <= len(scenes) <= 2: err.append(f"{len(scenes)} big scenes")
    for x in scenes:
        if not 25 <= x <= 58: err.append(f"big scene of {x:.0f}s")
    slow = [i["secs"] for i in items if i["k"] == "S"]
    if not 2 <= len(slow) <= 5 or not all(4 <= x <= 6 for x in slow): err.append(f"slow shots {slow}")
    plants, returns = (sorted(set(re.findall(r"\{%s: ([^}]*)\}" % t, whole))) for t in ("PLANT", "RETURN"))
    if not plants or plants != returns: err.append(f"objects planted {plants}, returned {returns}")
    parts, tail = [], []
    for i in items + [dict(k="H", text="")]:
        if i["k"] == "H": parts.append(tail); tail = [i["text"]]
        elif i["k"] in "NFV": tail.append(q(i))
    acts = [x for x in parts if x and re.match(r"ACT|MIDPOINT", x[0])]
    asked = sum("?" in " ".join(x[-2:]) for x in acts)
    # Questions and statements both pull. All of one kind sounds like a formula (cold read, 26 Dec 2026).
    if len(acts) > 2 and not 1 <= asked <= len(acts) * 0.7: err.append(f"{asked} of {len(acts)} acts end on a question: mix questions and statements")
    # Q2 of SCRIPT-QA.md: every character line needs a CONFIRMED row in quotes.tsv (speaker, quote, status, page, note)
    norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
    qf = folder / "quotes.tsv"
    rows = [r.split("\t") for r in qf.read_text(encoding="utf-8").splitlines()[1:]] if qf.exists() else []
    proved = {norm(r[1]) for r in rows if len(r) >= 4 and r[2] == "CONFIRMED" and r[3].startswith("http")}
    for i in lines:
        if i["k"] == "V" and norm(q(i)) not in proved: err.append(f"{i['id']} quote not confirmed in quotes.tsv: {q(i)[:50]}")
        for bit in re.findall(r'"([^"]+)"', cue(i["text"]) or ""):
            if norm(bit) not in norm(q(i)): err.append(f"{i['id']} performance note points at words that aren't in the line: {bit}")
        if i["k"] == "V" and not i["scene"].startswith(("TALKING CLIP:", "VOICE OVER THE SCENE:")): err.append(f"{i['id']} character line without a talking clip")
    print(f"{folder.name}: {total} words (N {cnt['N']} F {cnt['F']} V {cnt['V']}), {len(lines)} lines, ~{mins:.1f} min, "
          f"avg sentence {sum(lens)/len(lens):.1f}, FACE {share:.1%} x{len(seen_fc)}, question {qt:.0f}s, answer {pos:.0%}, sub {sp:.0%}, "
          f"big scenes {[round(x) for x in scenes]}, slow shots {slow}, character lines {sum(i['k'] == 'V' for i in lines)}")
    for e in err: print("   !", e)
    return not err

if __name__ == "__main__":
    ok = [build(f) for f in sys.argv[1:]]
    sys.exit(0 if all(ok) else 1)
