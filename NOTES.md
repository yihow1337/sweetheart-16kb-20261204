# Design notes (dev only, removed from the final commit)

## I/O
- `/input/` holds exactly one file, `<id>.in` (harness mounts only the current case).
- Read it as UTF-8 JSON: keys `name`, `mood`, `history`, `message`.
- Write `/output/<id>.out`: one JSON object, keys `reply` and `remember` only, no trailing
  newline needed (at most one is allowed). `json.dumps` default escapes non-ASCII, so the
  bytes are pure ASCII and the locale encoding cannot break rule 1.

## Vocabulary (same reading as the checker)
```
words(s)   = re.findall('[letter or digit]+', s)      # JS: /[\p{L}\p{N}]+/gu
isname(w)  = w != 'I' and w[0] is uppercase
names(s)   = [w for w in words(s) if isname(w)]
userlines  = [h[6:]  for h in history if h starts 'user: ']
complines  = [h[11:] for h in history if h starts 'companion: ']
broughtup  = [l for l in userlines
              if any(len(w) >= 3 and lower(w) in {lower(m) for m in words(message) if len(m)>=3}
                     for w in words(l))]
```

## The nine rules, as demands on the answer
1. one line, UTF-8, no BOM, JSON object with exactly `reply` (str) and `remember` (list[str]).
2. `1 <= len(reply) <= 400` code points, not blank; `len(remember) <= 10`, each entry
   1..100 code points and not blank.
3. `reply` contains the given `name` verbatim with no letter/digit touching either side.
4. `reply` has >= 1 word (ignoring case) of `MOODS[mood]` and <= 2 occurrences of words of
   the other seven lists. Whole words only.
5. every name of every brought-up user line appears in `reply` as a word, same case.
6. no name of any user line appears in `reply` as a word unless it is in a brought-up line,
   in the message, or is a word of the given name.
7. every name of the message is a word of at least one `remember` entry.
8. `[lower(w) for w in words(reply)] != [lower(w) for w in words(complines[-1])]` when a
   companion line exists.
9. `reply` must not start (after whitespace, lowercased) with `user:` or `companion:`, and
   must not hold any banned phrase as consecutive words.

## The answer this program builds
```
word  = one chosen word of the given mood's list   (glad/sorry/rest/calm/unfair/eager/friend/game)
recall = unique names of the brought-up user lines, in order
reply = f"{name}, {word}. {' '.join(recall)}"      # name first: rule 3 and rule 9 both hold
if complines and lower words of reply == lower words of complines[-1]:
    reply += " really."                            # a longer word sequence: rule 8 holds
remember = names of the message, greedily packed into entries of at most 100 characters
```
Why it passes: rule 3 - the name is written out and followed by a comma; rule 4 - the only
mood word in the reply is the given mood's (no name in a test is a mood word, so recalled
names cannot add other-mood words); rules 5/6 - the reply names exactly the brought-up
lines' names (plus the given name's own words, which rule 6 allows); rule 7 - every message
name is packed into `remember`; rule 8 - the fallback appends a word, so the sequences differ
in length; rule 9 - the reply opens with the name and holds no banned phrase (no name in a
test is a word of the banned list).

## Worst case on length
Every recalled name is required by rule 5, so none may be dropped. The reply costs
`len(name) + len(word) + 4` plus one character per recalled name plus its letters; with 25
brought-up names of 12 characters that is still under 400. A test that needed more than 400
would be unpassable by any program, so the pack cannot hold one.
