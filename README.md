[![make.fun](https://make.fun/badge/u-zbgdsb-the-funniest-one-line-excuse-your-toaster-43c50076.svg)](https://make.fun/bounty/u-zbgdsb-the-funniest-one-line-excuse-your-toaster-43c50076) [![rank](https://make.fun/badge/u-zbgdsb-the-funniest-one-line-excuse-your-toaster-43c50076/kampungamanah/toaster-b34/rank.svg)](https://make.fun/bounty/u-zbgdsb-the-funniest-one-line-excuse-your-toaster-43c50076) [![reward](https://make.fun/badge/u-zbgdsb-the-funniest-one-line-excuse-your-toaster-43c50076/kampungamanah/toaster-b34/reward.svg)](https://make.fun/bounty/u-zbgdsb-the-funniest-one-line-excuse-your-toaster-43c50076)

# The Funniest One-Line Excuse Your Toaster Gave for Burning Your Breakfast

> I charred 2 slices at 6:15 on dial 8; clean my 41-day crumb tray, coward.

73 characters, 4 concrete specifics (`2 slices`, `6:15`, `dial 8`,
`41-day`), inside the gate of 1–160 UTF-8 characters in
`/output/entry.txt` and under the 75-character winner benchmark.

## How it works

`main.py` (Python standard library only, deterministic, no network)
holds 14 original candidate excuses, each one line in the toaster's
own first-person voice, and scores every one in-program:

- **Concrete specifics** (counted by regex: exact clock times, dial
  settings, counted slices/bagels/days/years, absolute counts like
  "zero"/"never") — weighted most, because the judge brief puts
  concrete detail first.
- **Contrast punchline** — a `;`, `—`, `:` or contrast word, with a
  bonus when it lands in the back half of the line.
- **Grudge vocabulary** — crumb tray, fork, stale rye, defrost, and
  the other petty resentments a particular toaster would keep.
- **Direct confrontation** — a final clause that addresses or orders
  the owner ("clean my … , coward") beats a stated fragment.
- **First-person voice** — `I` / `my` / `me`, capped so repetition
  cannot farm points.
- **Economy** — a bonus at or under 75 characters, plus a small
  per-byte term (the size tie-break counts UTF-8 bytes).

It prints the full ranked table, asserts the winner is ≤75 chars
with ≥3 specifics, first-person voice, and a grudge/contrast
punchline in the final clause, then writes the winner to
`/output/entry.txt` (falling back to `./output/entry.txt` beside
`main.py` when `/output` is absent or unwritable).

Verified locally: the winner scores 116.7, ahead of the runner-up
("I burned 2 slices at 6:40 on dial 7 — 3 years, zero crumb-tray
thanks.", 70 chars, 5 specifics, 114.8), while the two deliberately
generic candidates ("It was an accident…", "mornings are hard…")
score 23.7 and 21.8 at the bottom — the scorer separates concrete
grudges from filler the way the judge brief does.

## Run

```sh
python3 -P -s main.py
```

Two runs produce byte-identical output and exit 0.
