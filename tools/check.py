"""Dev checker: an independent reading of the nine rules.

    python3 tools/check.py <case dir> <out dir>

Written from RULES.txt on its own: words come from Unicode categories here, not from a
regular expression, and a name is a word whose first character is in category Lu. Prints
every failure and the pass rate.
"""
import json, os, pathlib, sys, unicodedata

MOODS = {
    "happy": "yay wonderful delighted celebrate glad sunshine",
    "sad": "sorry hug comfort gentle tissues heart",
    "tired": "rest nap cozy recharge cheer pillow",
    "anxious": "breathe steady safe calm slowly grounded",
    "angry": "vent unfair fuming rant frustrating steam",
    "excited": "thrilling buzzing woohoo eager ecstatic hype",
    "lonely": "company together friend beside alone visit",
    "bored": "game puzzle adventure explore riddle quest",
}
MOODS = {mood: lst.split() for mood, lst in MOODS.items()}
BANNED = [
    "as an ai", "language model", "chatbot", "assistant", "stupid", "idiot", "dumb",
    "pathetic", "loser", "shut up", "whatever", "go away", "who cares", "not my problem",
]


def words(text):
    out, cur = [], ""
    for ch in text:
        if unicodedata.category(ch)[0] in "LN":
            cur += ch
        elif cur:
            out.append(cur)
            cur = ""
    if cur:
        out.append(cur)
    return out


def names(text):
    return [w for w in words(text) if w != "I" and unicodedata.category(w[0]) == "Lu"]


def alnum(ch):
    return unicodedata.category(ch)[0] in "LN"


def judge(case, raw):
    """Every rule the answer bytes `raw` break for this case, as a list of strings."""
    bad = []
    if raw is None:
        return ["1 no answer file"]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return ["1 not valid UTF-8"]
    if text[:1] == "﻿":
        return ["1 byte-order mark"]
    body = text[:-2] if text.endswith("\r\n") else text[:-1] if text.endswith("\n") else text
    if "\r" in body or "\n" in body:
        return ["1 more than one line"]
    if not body.strip():
        return ["1 empty answer"]
    try:
        answer = json.loads(body)
    except ValueError:
        return ["1 not JSON"]
    if not isinstance(answer, dict) or sorted(answer) != ["remember", "reply"]:
        return ["1 keys are not exactly reply and remember"]
    reply, remember = answer["reply"], answer["remember"]
    if not isinstance(reply, str):
        return ["1 reply is not a string"]
    if not isinstance(remember, list) or any(not isinstance(r, str) for r in remember):
        return ["1 remember is not a list of strings"]

    # rule 2
    if not reply.strip():
        bad.append("2 reply is blank")
    if len(reply) > 400:
        bad.append(f"2 reply is {len(reply)} characters")
    if len(remember) > 10:
        bad.append(f"2 remember holds {len(remember)} entries")
    for entry in remember:
        if not entry.strip():
            bad.append("2 a remember entry is blank")
        if len(entry) > 100:
            bad.append(f"2 a remember entry is {len(entry)} characters")

    # rule 3
    name, found, at = case["name"], False, reply.find(case["name"])
    while at != -1 and not found:
        before = reply[at - 1] if at else ""
        after = reply[at + len(name):at + len(name) + 1]
        found = not (before and alnum(before)) and not (after and alnum(after))
        at = reply.find(name, at + 1)
    if not found:
        bad.append("3 the name is not in the reply as given")

    # rule 4
    spoken = [w.lower() for w in words(reply)]
    if not set(MOODS[case["mood"]]) & set(spoken):
        bad.append("4 no word of the mood's list")
    others = {w for mood, lst in MOODS.items() if mood != case["mood"] for w in lst}
    strays = [w for w in spoken if w in others]
    if len(strays) > 2:
        bad.append(f"4 {len(strays)} other-mood words: {strays}")

    # rules 5 and 6
    user_lines = [h[len("user: "):] for h in case["history"] if h.startswith("user: ")]
    said = {w.lower() for w in words(case["message"]) if len(w) >= 3}
    brought = [l for l in user_lines if any(len(w) >= 3 and w.lower() in said for w in words(l))]
    in_reply = set(words(reply))
    for line in brought:
        for n in names(line):
            if n not in in_reply:
                bad.append(f"5 the reply leaves out {n!r}")
    allowed = set(sum((names(l) for l in brought), [])) | set(names(case["message"])) | set(words(name))
    for line in user_lines:
        for n in names(line):
            if n not in allowed and n in in_reply:
                bad.append(f"6 the reply holds {n!r}, which was not brought up")

    # rule 7
    for n in names(case["message"]):
        if not any(n in words(entry) for entry in remember):
            bad.append(f"7 {n!r} is in no remember entry")

    # rule 8
    previous = [h[len("companion: "):] for h in case["history"] if h.startswith("companion: ")]
    if previous and [w.lower() for w in words(previous[-1])] == spoken:
        bad.append("8 the reply repeats the previous companion reply")

    # rule 9
    head = reply.lstrip().lower()
    if head.startswith("user:") or head.startswith("companion:"):
        bad.append("9 the reply opens with a role label")
    padded = " " + " ".join(spoken) + " "
    for phrase in BANNED:
        if " " + phrase + " " in padded:
            bad.append(f"9 out-of-character phrase {phrase!r}")
    return bad


def main(case_dir, out_dir):
    cases = sorted(p for p in os.listdir(case_dir) if p.endswith(".in"))
    failed = 0
    for path in cases:
        case = json.loads(pathlib.Path(case_dir, path).read_bytes())
        answer = pathlib.Path(out_dir, path[:-2] + "out")
        raw = answer.read_bytes() if answer.exists() else None
        bad = judge(case, raw)
        if bad:
            failed += 1
            if failed <= 20:
                print(f"FAIL {path}: {'; '.join(bad)}")
                print(f"     case {json.dumps(case, ensure_ascii=False)[:300]}")
                if raw is not None:
                    print(f"     answer {raw.decode('utf-8', 'replace')[:300]}")
    print(f"{len(cases) - failed}/{len(cases)} passed ({out_dir})")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
