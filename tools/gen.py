"""Dev generator: designed and random cases, seeded.

    python3 tools/gen.py <dir> [count]

Writes <dir>/<id>.in, one JSON line each, half of them with JSON escapes for every
non-ASCII character. Every case keeps the input format the rules promise: the user lines
and the message are lower case but for names and the word I, the marks are . , ! ? ' :
only, names never spell a mood word or an out-of-character word, the history holds at most
60 lines and the name 1 to 40 characters.
"""
import json, os, pathlib, random, sys

WORDS = """day week desk mug bowl train bus stop market garden window rain coffee tea book
film song room flat kitchen table chair phone bike walk shop class exam test paper work
shift team game1 plan trip meeting kettle plant lamp door street bread cheese apple pasta
laptop charger shoes coat hat umbrella key wallet ticket bill rent shelf drawer towel soap
candle mirror clock radio letter photo album poster pillowcase blanket""".split()
SHORT = "a an i my me it is at to of on in no so up we he do if by or ok".split()
BIG = """knocked escaped sent plays taught moved ate wants arrives snores sold broke spilled
borrowed cooked cleaned painted fixed missed found lost called visited helped left arrived
started finished opened closed carried dropped""".split()
PEOPLE = """Miso Rosa Peanut Delia Toby Bea Victor Wilhelmina Quentin Marisol Bramble Gideon
Hollis Tui Moana Priya Ana Sam Teo Lulu Ama Noor Yusuf Ingrid Mateo Hana Kofi Zane Elif
Bodhi Freya Otto Nadia Rafa Suki Pablo Esme Jonas Clio Wren""".split()
ACCENTED = "Renée Søline Café Lumière Valparaíso Zoë Jürgen Mónica Ängla Łukasz Mihály Ísak Ngô Çetin".split()
PLACES = "Lisbon Seville Oslo Kyoto Nantes Bergen Dakar Porto Hobart Ghent Tromsø Córdoba Kraków".split()
GIVEN = (
    PEOPLE[:12]
    + ACCENTED
    + "Mary-Jane D'Arcy O'Neill Jean-Paul Anne-Marie Zeynep Wilhelmina Bartholomew Guðrún Örjan".split()
    + ["X", "Jo", "Li", "Ng", "Mackenzie", "Alexandrina-Wilhelmina-Josephine", "ÉlodieÉlodie"]
)
MOODS = "happy sad tired anxious angry excited lonely bored".split()
MOODWORDS = {
    "happy": "yay wonderful delighted celebrate glad sunshine".split(),
    "sad": "sorry hug comfort gentle tissues heart".split(),
    "tired": "rest nap cozy recharge cheer pillow".split(),
    "anxious": "breathe steady safe calm slowly grounded".split(),
    "angry": "vent unfair fuming rant frustrating steam".split(),
    "excited": "thrilling buzzing woohoo eager ecstatic hype".split(),
    "lonely": "company together friend beside alone visit".split(),
    "bored": "game puzzle adventure explore riddle quest".split(),
}


def user_line(rng, names, with_number=False, possessive=False):
    body = rng.sample(WORDS, rng.randint(1, 4)) + [rng.choice(BIG)]
    for n in names:
        body.insert(rng.randrange(len(body) + 1), n + ("'s" if possessive else ""))
    if with_number:
        body.insert(rng.randrange(len(body) + 1), str(rng.randint(10, 9999)))
    if rng.random() < 0.3:
        body.insert(0, "I")
    return "user: " + " ".join(body) + rng.choice([".", "", "!", "?", "", ""])


def companion_line(rng, name, mood):
    style = rng.randrange(5)
    word = rng.choice(MOODWORDS[mood])
    if style == 0:
        return f"companion: {name}, {word}."
    if style == 1:
        return f"companion: Oh {name}, {word}!"
    if style == 2:
        return f"companion: {word}, {name}."
    if style == 3:
        return f"companion: I am here {name}, we can {word} later."
    return "companion: " + " ".join(rng.sample(WORDS, 4)) + "."


def message(rng, lines, new_names):
    """A message sharing words with some of the user lines, plus its own new names."""
    bits = []
    for line in lines:
        pool = [w for w in line.split() if len(w) > 2]
        if pool:
            bits.append(rng.choice(pool).strip(".!?,'").lower() if rng.random() < 0.4 else rng.choice(pool).strip(".!?,"))
    bits += rng.sample(SHORT, rng.randint(1, 3))
    for n in new_names:
        bits.insert(rng.randrange(len(bits) + 1), n)
    rng.shuffle(bits)
    return " ".join(bits) + rng.choice(["", ".", "?"])


def planted(rng, case, mood):
    """A last companion line built to collide with a plain template answer."""
    name = case["name"]
    word = rng.choice(MOODWORDS[mood])
    recalled = recall_of(case)
    tail = " " + " ".join(recalled) if recalled else ""
    # The names a plain template answer would hold, in the order this program sorts them.
    ordered = " ".join(sorted(set(recalled)))
    plain = f"{name} {word} {ordered}".strip()
    return rng.choice(
        [
            f"companion: {name}, {word}.{tail}",
            f"companion: {name}, {word}. {' '.join(recalled)}" if recalled else f"companion: {name}, {word}.",
            f"companion: {name}, {word}!",
            f"companion: {name}, {word}. {' '.join(recalled)} really." if recalled else f"companion: {name}, {word}. really.",
            f"companion: Oh {name}, {word}, I remember{tail}.",
            # Planted to equal this program's own answer, and its fallbacks.
            f"companion: {plain}",
            f"companion: {plain}.",
            f"companion: {plain} {word}",
            f"companion: {plain} {word} {word}.",
            f"companion: {plain.upper()}!",
            f"companion: {plain.lower()}",
            f"companion: {name}, {word}, {ordered}!".replace(" ,", ","),
        ]
    )


def words_of(text):
    out, cur = [], ""
    for ch in text:
        if ch.isalnum():
            cur += ch
        elif cur:
            out.append(cur)
            cur = ""
    if cur:
        out.append(cur)
    return out


def recall_of(case):
    user_lines = [h[6:] for h in case["history"] if h.startswith("user: ")]
    said = {w.lower() for w in words_of(case["message"]) if len(w) > 2}
    out = []
    for line in user_lines:
        if any(len(w) > 2 and w.lower() in said for w in words_of(line)):
            out += [w for w in words_of(line) if w[0].isupper() and w != "I"]
    return list(dict.fromkeys(out))


def feasible(case):
    """Skip a case no program could answer: the required names will not fit."""
    need = len(case["name"]) + 40 + sum(len(n) + 1 for n in recall_of(case))
    msg_names = [w for w in words_of(case["message"]) if w[0].isupper() and w != "I"]
    return need <= 400 and all(len(n) <= 100 for n in msg_names) and sum(len(n) + 1 for n in msg_names) <= 900


def random_case(rng):
    mood = rng.choice(MOODS)
    name = rng.choice(GIVEN)
    history, carry = [], []
    for _ in range(rng.randrange(0, 14)):
        who = rng.random()
        if who < 0.6:
            names = rng.sample(PEOPLE + ACCENTED + PLACES + [name.split("-")[0], name], rng.randrange(0, 3))
            line = user_line(rng, names, rng.random() < 0.25, rng.random() < 0.25)
            history.append(line)
            carry.append(line[6:])
        else:
            history.append(companion_line(rng, name, mood))
    picked = rng.sample(carry, min(len(carry), rng.randrange(0, 3))) if carry else []
    new_names = rng.sample(PEOPLE + ACCENTED, rng.randrange(0, 4))
    case = {"name": name, "mood": mood, "history": history[:60], "message": message(rng, picked, new_names) or "ok"}
    if rng.random() < 0.45 and any(h.startswith("companion: ") for h in case["history"]):
        case["history"][max(i for i, h in enumerate(case["history"]) if h.startswith("companion: "))] = planted(rng, case, mood)
    return case


def designed():
    """One case for each trap the rules and the hidden-test description name."""
    out = []
    add = lambda name, mood, history, msg: out.append({"name": name, "mood": mood, "history": history, "message": msg})
    add("Ana", "tired", [], "hey, long day")
    add("X", "happy", [], "hi")
    add("Jo", "bored", [], "ok")
    add("Mary-Jane", "sad", ["user: my cat Miso knocked my mug off the desk"], "another mug broke")
    add("D'Arcy", "angry", ["user: Quentin ate my leftovers", "companion: D'Arcy, vent!"], "someone ate my leftovers again")
    add("Renée", "excited", ["user: my band plays at Café Lumière in room 101"], "tickets for 101 sold out")
    add("Søline", "lonely", ["user: Marisol moved to Valparaíso", "user: my dog Bramble snores"], "it is quiet tonight")
    add("Wilhelmina", "anxious", ["user: my tutor Tui helped with the exam"], "the exam is tomorrow")
    # a name followed by 's, a place and a person in one brought-up line
    add("Teo", "sad", ["user: Miso's bowl went with Rosa to Lisbon"], "the bowl is gone")
    # the given name's own words in a user line, brought up and not brought up
    add("Mary-Jane", "happy", ["user: my sister Mary painted the kitchen", "user: Jane left her coat"], "the kitchen looks good")
    add("Mary-Jane", "happy", ["user: my sister Mary painted the kitchen"], "nothing in common here")
    # a brought-up line with no name at all
    add("Sam", "tired", ["user: the kettle broke yesterday"], "the kettle is still broken")
    # a companion line sharing a word with the message and naming a distractor
    add("Lulu", "bored", ["user: Gideon taught me chess", "user: Hollis sent a letter", "companion: chess with Hollis is great"], "chess is boring now")
    # message shares only one and two letter words, and holds the word user
    add("Ama", "angry", ["user: my boss Victor is at the market"], "i am a user of it so no")
    # two words bringing up two lines, one word bringing up two lines
    add("Noor", "anxious", ["user: Tui borrowed my laptop", "user: Rosa cooked pasta"], "the laptop and the pasta are back")
    add("Noor", "anxious", ["user: Tui borrowed my laptop", "user: Rosa fixed the laptop"], "my laptop again")
    # the message gives one and three new names, one accented
    add("Kofi", "excited", [], "met someone called Tui at a bus stop")
    add("Kofi", "excited", [], "i met Tui, Renée and Mateo today")
    # a planted last companion reply equal to a plain template answer
    add("Ana", "tired", ["companion: Ana, rest."], "hello again")
    add("Ana", "tired", ["user: Miso broke a mug", "companion: Ana, rest. Miso"], "the mug is gone, Miso did it")
    add("Ana", "tired", ["companion: Ana, rest", "companion: rest, Ana", "companion: Ana, rest."], "hi there")
    add("Ana", "tired", ["companion: Oh Ana, I am so glad to hear it, truly, let us rest a while now."], "hey")
    add("Ana", "tired", ["user: Miso broke a mug", "companion: Ana, rest. Miso really."], "that mug again")
    # planted chains: this program's own answer, then its first and second fallback
    add("Ana", "tired", ["companion: Ana nap", "companion: Ana nap nap"], "hello")
    add("Ana", "tired", ["companion: Ana nap nap", "companion: Ana nap"], "hello")
    add("Ana", "tired", ["companion: Ana nap nap nap", "companion: Ana nap nap", "companion: Ana nap"], "hello")
    add("Ana", "tired", ["user: Miso broke a mug", "companion: Ana nap Miso", "companion: ANA NAP MISO"], "that mug again")
    add("Ana", "tired", [f"companion: Ana{' nap'*i}" for i in range(1, 21)], "hey")
    # names that collide: a recalled name is also the given name's word
    add("Rosa", "sad", ["user: Rosa the cat sat on my book"], "the book is torn")
    # 55 lines with the brought-up line near the start, 60 lines, companion only
    add(
        "Ingrid",
        "lonely",
        ["user: my neighbour Otto fixed the window"]
        + [f"user: the day {i} was long" for i in range(27)]
        + [f"companion: I hear you {i}" for i in range(27)],
        "the window rattles again",
    )
    add("Ingrid", "lonely", [f"companion: hello {i}" for i in range(60)], "hi")
    add("Ingrid", "lonely", [f"user: nothing {i} here" for i in range(60)], "hi")
    # many names in the message: chunking for rule 7
    add("Esme", "happy", [], "i met " + ", ".join(PEOPLE[:30]) + " today")
    add("Esme", "happy", [], "i met " + " and ".join(["Alexandrina"] * 1 + PEOPLE[:12]) + " at the party")
    # many recalled names in one brought-up line
    add("Zane", "bored", ["user: " + " ".join(PEOPLE[:20]) + " played a long board game with me"], "that board was fun")
    # digits as the bringing-up word, accented name in the brought-up line
    add("Hana", "tired", ["user: Ngô left flat 214 at noon"], "flat 214 is empty now")
    # a user line holding the given name itself, brought up
    add("Yusuf", "angry", ["user: Yusuf is what my boss calls me at the market"], "the market was awful")
    # apostrophe name in the brought-up line, and a 1 character name word
    add("Freya", "sad", ["user: D'Arcy spilled tea on my letter"], "the letter is ruined")
    for case in out:
        case.setdefault("mood", "happy")
    return out


def main(target, count, seed=20261204):
    pathlib.Path(target).mkdir(parents=True, exist_ok=True)
    for stale in os.listdir(target):
        if stale.endswith(".in"):
            os.remove(os.path.join(target, stale))
    rng = random.Random(seed)
    cases = designed()
    skipped = 0
    while len(cases) < count:
        case = random_case(rng)
        if feasible(case):
            cases.append(case)
        else:
            skipped += 1
    for i, case in enumerate(cases):
        escaped = i % 2 == 0
        line = json.dumps(case, ensure_ascii=escaped) + "\n"
        pathlib.Path(target, f"c{i:05d}.in").write_text(line, encoding="utf-8")
    print(f"wrote {len(cases)} cases to {target} ({skipped} infeasible skipped)")


if __name__ == "__main__":
    main(*[sys.argv[1]] + [int(a) for a in sys.argv[2:]])
