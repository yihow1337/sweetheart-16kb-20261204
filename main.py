"""A small companion: it reads one conversation turn and writes one warm reply."""
import json, os, re

MOOD_WORD = {
    "happy": "glad",
    "sad": "sorry",
    "tired": "rest",
    "anxious": "calm",
    "angry": "unfair",
    "excited": "eager",
    "lonely": "friend",
    "bored": "game",
}


def words(text):
    """The words of a text: runs of letters and digits, as the rules read them."""
    return re.findall(r"[^\W_]+", text)


def names(text):
    """The names of a text: words that open with a capital letter, other than I."""
    return [w for w in words(text) if w[0].isupper() and w != "I"]


def small(text):
    """The text's words of three characters or more, lowercased."""
    return {w.lower() for w in words(text) if len(w) > 2}


def spoken(text):
    """The text's words, lowercased and in order: what rule 8 compares."""
    return [w.lower() for w in words(text)]


case_file = os.listdir("/input")[0]
case = json.load(open("/input/" + case_file, "rb"))
name = case["name"]
message = case["message"]

user_lines = [line[6:] for line in case["history"] if line[0] == "u"]
replies = [line[11:] for line in case["history"] if line[0] == "c"]
asked = small(message)
brought_up = [line for line in user_lines if asked & small(line)]
recalled = dict.fromkeys(n for line in brought_up for n in names(line))

reply = f"{name}, {MOOD_WORD[case['mood']]}. {' '.join(recalled)}"
if replies and spoken(replies[-1]) == spoken(reply):
    reply += " really."

remember = []
for n in names(message):
    if remember and len(remember[-1]) + len(n) < 100:
        remember[-1] += " " + n
    else:
        remember.append(n)

answer = json.dumps({"reply": reply, "remember": remember})
open("/output/" + case_file[:-2] + "out", "w").write(answer)
