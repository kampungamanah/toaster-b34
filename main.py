#!/usr/bin/env python3
"""Pick the funniest guilty-toaster excuse from original candidates.

Gate: /output/entry.txt must be UTF-8 text of 1-160 characters.
Winner benchmark used here: <=75 chars, >=3 concrete specifics
(dial setting, exact time, counted slices/days), first-person toaster
voice, and a grudge/contrast punchline in the final clause.
Stdlib only; deterministic; no network.
"""

import os
import re
import sys

# Original candidates, written for this entry. Each is one line in the
# toaster's own voice; the scorer below decides, not list position.
CANDIDATES = [
    "I charred 2 slices at 6:15 on dial 8; clean my 41-day crumb tray, coward.",
    "I burned 2 slices at 6:40 on dial 7 — 3 years, zero crumb-tray thanks.",
    "Dial 6, 7:03, 2 slices: I cremated breakfast; my tray is 41 days full.",
    "Sorry, dial 9 at 7:20 plus 2 frozen slices — I panicked, you never defrost.",
    "I burned 1 bagel at 6:05 on dial 5; 90 days of crumbs made me do it.",
    "You set me to 8 at 6:50 for 2 slices; I just obeyed your arson order.",
    "I blackened 2 slices at 7:11 on dial 4; blame the jam you fed me Tuesday.",
    "My bad: 3 slices, dial 7, 6:33 — I was still mad about the fork incident.",
    "I torched 2 slices at 6:58 on dial 6; you have not wiped me since March.",
    "It was an accident and I am very sorry about your breakfast this morning.",
    "I burned your toast because mornings are hard and nobody appreciates me.",
    "2 slices, 7:02, dial 9: I gave you charcoal, you gave me stale rye again.",
    "I scorched 1 slice at 6:20 on dial 3; the other slot gets all the love.",
    "You poked me with a fork at 6:45, so I burned 2 slices on dial 7. Fair.",
]

# A concrete specific: a counted thing, a clock time, a dial setting,
# a weekday/month anchor, or an absolute count word like "zero".
SPECIFIC_RE = re.compile(
    r"\b\d{1,2}:\d{2}\b"                       # exact time, e.g. 6:15
    r"|\bdial\s*\d+\b"                         # dial setting
    r"|\b\d+\s*(?:slices?|bagels?|days?|years?|crumbs?)\b"
    r"|\b\d+-day\b"
    r"|\b(?:zero|never|once|twice|since\s+\w+|tuesday|march)\b",
    re.IGNORECASE,
)
VOICE_RE = re.compile(r"\b(?:I|my|me)\b")
CONTRAST_RE = re.compile(r"(?:;|—|:|\bbut\b|\bstill\b|\bso\b|\bfair\b)", re.IGNORECASE)
GRUDGE_WORDS = (
    "crumb", "tray", "clean", "coward", "never", "fork", "stale",
    "wipe", "wiped", "defrost", "jam", "love", "thanks", "arson",
    "mad", "appreciates", "again",
)
# A final clause that confronts the owner directly (an imperative or a
# second-person accusation) is a stronger punchline than a fragment:
# the grudge is aimed at someone, not just stated.
DIRECT_TAIL_RE = re.compile(
    r"\b(?:you|your|clean|blame|coward)\b", re.IGNORECASE
)


def specifics(line):
    """Return the concrete specifics found in a line."""
    return SPECIFIC_RE.findall(line)


def score(line):
    """Score one candidate; higher is funnier by the benchmark.

    Specifics dominate (the judge brief puts concrete detail first),
    then a back-half contrast punchline and grudge vocabulary, then
    first-person voice, then economy under the 75-char benchmark.
    """
    found = specifics(line)
    points = 14.0 * len(found)

    contrast = list(CONTRAST_RE.finditer(line))
    if contrast:
        points += 10.0
        # Punchline must land in the back half of the line.
        if contrast[-1].start() >= len(line) // 2:
            points += 8.0

    lowered = line.lower()
    points += 4.0 * sum(1 for word in GRUDGE_WORDS if word in lowered)
    points += 3.0 * min(len(VOICE_RE.findall(line)), 3)

    tail = line[len(line) // 2:]
    if DIRECT_TAIL_RE.search(tail):
        points += 9.0

    if len(line) <= 75:
        points += 10.0
    # Economy by UTF-8 bytes (the size tie-break counts bytes), but
    # never reward empty brevity enough to beat a specific line.
    points += max(0.0, (90 - len(line.encode("utf-8"))) / 10.0)
    return points


def validate_candidates():
    """Every candidate must itself be a legal one-line entry.

    Checking only the winner would let a malformed line (blank,
    multi-line, over the 160-char gate, or a duplicate that fakes
    depth) sit in the pool unnoticed; the pool is part of the entry.
    """
    assert len(set(CANDIDATES)) == len(CANDIDATES), "candidates must be unique"
    for line in CANDIDATES:
        assert line == line.strip() and line, "candidate must be non-blank, trimmed"
        assert "\n" not in line and "\r" not in line, "candidate must be one line"
        assert 1 <= len(line) <= 160, "candidate outside 1-160 char gate"


def ranked():
    validate_candidates()
    rows = [(score(line), line) for line in CANDIDATES]
    # Deterministic tie-break: higher score, then shorter, then text.
    rows.sort(key=lambda row: (-row[0], len(row[1]), row[1]))
    return rows


def main():
    rows = ranked()
    print(f"{'rank':<5}{'score':<8}{'chars':<7}{'specs':<7}line")
    for rank, (points, line) in enumerate(rows, start=1):
        print(f"{rank:<5}{points:<8.1f}{len(line):<7}{len(specifics(line)):<7}{line}")

    best = rows[0][1]
    # Determinism is part of the gate: re-ranking the same pool must
    # reproduce the identical table, or two grader runs could differ.
    assert ranked() == rows, "ranking must be deterministic"
    assert len(CANDIDATES) >= 12, "need at least 12 candidates"
    assert 1 <= len(best) <= 160, "gate: 1-160 characters"
    # The gate counts UTF-8 text; a multibyte winner must also fit
    # when encoded, not only when counted as Python characters.
    assert len(best.encode("utf-8")) <= 160, "gate: <=160 UTF-8 bytes"
    assert best.encode("utf-8").decode("utf-8") == best
    assert len(best) <= 75, "benchmark: winner must be <=75 chars"
    assert len(specifics(best)) >= 3, "benchmark: >=3 concrete specifics"
    assert VOICE_RE.search(best), "benchmark: first-person toaster voice"
    tail = best[len(best) // 2:]
    assert CONTRAST_RE.search(best) and any(
        word in tail.lower() for word in GRUDGE_WORDS
    ), "benchmark: grudge/contrast punchline in the final clause"
    assert "\n" not in best and best == best.strip()

    # Grader path first; fall back to ./output beside main.py when
    # /output is absent or unwritable (plain local runs).
    candidates = [
        "/output",
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "output"),
    ]
    out_path = None
    for out_dir in candidates:
        try:
            os.makedirs(out_dir, exist_ok=True)
            path = os.path.join(out_dir, "entry.txt")
            with open(path, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(best + "\n")
            out_path = path
            break
        except OSError:
            continue
    assert out_path is not None, "could not write entry.txt anywhere"

    print()
    print(f"winner ({len(best)} chars, {len(specifics(best))} specifics): {best}")
    print(f"wrote {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
