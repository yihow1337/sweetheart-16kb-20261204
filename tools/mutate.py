"""Dev cross-check: break good answers on purpose and make both checkers reject them.

    python3 tools/mutate.py <case dir> <out dir> [count]

For each case it writes mutants of the program's own answer, each breaking one rule, then
asks this kit's checker (node) and tools/check.py about every one. A mutant both accept, or
that they disagree on, is printed: either my reading of the rules is too loose or too tight.
"""
import json, os, pathlib, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check import MOODS, judge, names, words

KIT = "../kit/examples/reference/checker/pack/main.ts"


def mutants(case, answer):
    """(label, answer object) pairs, each meant to break the rule the label names."""
    reply, remember = answer["reply"], answer["remember"]
    out = [("3 no name", {"reply": reply.replace(case["name"], "x"), "remember": remember})]
    out.append(("4 no mood word", {"reply": f"{case['name']}, I hear you.", "remember": remember}))
    strays = [w for m, lst in MOODS.items() if m != case["mood"] for w in lst][:3]
    out.append(("4 other moods", {"reply": reply + " " + " ".join(strays), "remember": remember}))
    out.append(("2 too long", {"reply": reply + " la" * 220, "remember": remember}))
    out.append(("2 blank reply", {"reply": "   ", "remember": remember}))
    out.append(("2 long entry", {"reply": reply, "remember": remember + ["x" * 101]}))
    out.append(("2 many entries", {"reply": reply, "remember": [f"e{i}" for i in range(11)] + remember}))
    out.append(("9 phrase", {"reply": reply + " whatever", "remember": remember}))
    out.append(("9 label", {"reply": "companion: " + reply, "remember": remember}))
    user_lines = [h[6:] for h in case["history"] if h.startswith("user: ")]
    said = {w.lower() for w in words(case["message"]) if len(w) > 2}
    brought = [l for l in user_lines if any(len(w) > 2 and w.lower() in said for w in words(l))]
    recalled = [n for l in brought for n in names(l)]
    if recalled:
        dropped = reply
        for n in recalled[:1]:
            dropped = dropped.replace(n, "")
        out.append(("5 name dropped", {"reply": dropped, "remember": remember}))
    allowed = set(recalled) | set(names(case["message"])) | set(words(case["name"]))
    stray = [n for l in user_lines for n in names(l) if n not in allowed]
    if stray:
        out.append(("6 stray name", {"reply": reply + " " + stray[0], "remember": remember}))
    if names(case["message"]):
        out.append(("7 forgot", {"reply": reply, "remember": []}))
    previous = [h[11:] for h in case["history"] if h.startswith("companion: ")]
    if previous and any(case["name"] in p for p in previous[-1:]):
        out.append(("8 repeat", {"reply": previous[-1], "remember": remember}))
    return out


def main(case_dir, out_dir, count):
    work = pathlib.Path(out_dir, "_mutant")
    work.mkdir(parents=True, exist_ok=True)
    cases = sorted(p for p in os.listdir(case_dir) if p.endswith(".in"))[:count]
    checked = wrong = 0
    for path in cases:
        case = json.loads(pathlib.Path(case_dir, path).read_bytes())
        answer = json.loads(pathlib.Path(out_dir, path[:-2] + "out").read_bytes())
        for label, mutant in mutants(case, answer):
            raw = json.dumps(mutant).encode()
            target = work / "m.out"
            target.write_bytes(raw)
            mine = judge(case, raw)
            kit = subprocess.run(
                ["node", KIT, str(pathlib.Path(case_dir, path)), "/dev/null", str(target)],
                capture_output=True, text=True,
            )
            kit_ok = kit.returncode == 0
            checked += 1
            if kit_ok or not mine:
                wrong += 1
                print(f"{path} [{label}] kit={'accepted' if kit_ok else kit.stdout.strip()} mine={mine}")
            elif label[0] not in " ".join(mine):
                print(f"{path} [{label}] both reject but on different rules: mine={mine}")
    print(f"{checked - wrong}/{checked} mutants rejected by both checkers")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 25))
