#!/usr/bin/env python3
"""Adulthood, Reviewed in One Sentence.

Writes one funny, painfully honest sentence in the voice of an online
store review of being an adult to /output/entry.txt.

The program holds several candidate reviews, scores each one the way
the judge brief weighs them (store-review voice first, then specific
adult experiences a reader winces at, then brevity), keeps only the
candidates that pass the gate (UTF-8, 1-160 characters, one sentence,
at most 25 words, single line), and writes the winner.
"""

import os
import re
import sys

# Candidate reviews, drafted from scratch. Each tries a different
# angle on adult life: bills, laundry, sleep, cancelled plans, and
# quietly pretending to know what you are doing.
CANDIDATES = [
    "2 stars: Nobody warned me that being an adult is just paying bills, "
    "doing laundry, and pretending I know what I am doing.",
    "1 star: Adulthood is Googling how to boil an egg while your back "
    "hurts and your laundry judges you from the chair.",
    "2 stars: I can eat cake for dinner now, but my back hurts from "
    "sleeping wrong and cancelled plans feel like a gift.",
    "3 stars: Nobody told me adulthood means being tired all day, wide "
    "awake at midnight, and thrilled when plans get cancelled.",
    # Sharpened winner: the header carries the star rating, the
    # would-not-recommend complaint, and the word adulthood, then
    # three precise winces follow. Bills eating the paycheck names
    # the money pain, a back hurt by sleeping wrong names the sleep
    # pain with its joke intact, and clean laundry living on the
    # chair names the washed-but-never-put-away shame exactly.
    "1 star, would not recommend adulthood: bills eat my paycheck, "
    "my back hurts from sleeping wrong, and clean laundry lives "
    "on the chair.",
]

# Specific adult experiences named in the judge brief and close kin.
SPECIFICS = [
    "bills", "paycheck", "rent", "laundry", "sleeping", "sleep",
    "back", "egg", "cake", "cancelled", "tired", "midnight",
    "sunday", "small talk",
]


def word_count(text):
    return len(text.split())


def is_one_sentence(text):
    """Exactly one sentence: one terminal mark, at the very end."""
    stripped = text.strip()
    if not stripped or stripped[-1] not in ".!?":
        return False
    # No other sentence-ending punctuation inside the line.
    return len(re.findall(r"[.!?]", stripped)) == 1


def passes_gate(text):
    if "\n" in text or "\r" in text:
        return False
    if not (1 <= len(text) <= 160):
        return False
    if not text.strip():
        return False
    if word_count(text) > 25:
        return False
    if not is_one_sentence(text):
        return False
    if "http" in text.lower() or "www." in text.lower():
        return False
    return True


def score(text):
    """Judge-brief scoring: review voice, specific truths, brevity."""
    low = text.lower()
    points = 0.0
    # Store-review voice: a star rating and would-not-recommend energy.
    if "star" in low:
        points += 2.0
    if "would not recommend" in low or "not recommend" in low:
        points += 2.0
    # Specific adult experiences a reader winces in recognition at.
    for word in SPECIFICS:
        if word in low:
            points += 1.0
    # Precision bonus: an exact wince beats a vague mention. Sleeping
    # wrong, clean laundry on the chair, and bills eating a paycheck
    # each name the experience so precisely it needs no explanation.
    for phrase in ("sleeping wrong", "clean laundry", "eat my paycheck",
                   "lives on the chair", "cancelled plans"):
        if phrase in low:
            points += 0.75
    # Brevity: every word should earn its place.
    points -= 0.05 * word_count(text)
    return points


def pick_winner(candidates):
    valid = [c for c in candidates if passes_gate(c)]
    if not valid:
        raise SystemExit("no candidate passes the gate")
    return max(valid, key=score)


def output_path():
    try:
        os.makedirs("/output", exist_ok=True)
        probe = os.path.join("/output", ".write-probe")
        with open(probe, "w", encoding="utf-8") as fh:
            fh.write("ok")
        os.remove(probe)
        return "/output/entry.txt"
    except OSError:
        os.makedirs("output", exist_ok=True)
        return os.path.join("output", "entry.txt")


def main():
    winner = pick_winner(CANDIDATES)
    path = output_path()
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(winner)
    print(f"wrote {path}")
    print(f"entry: {winner}")
    print(f"chars: {len(winner)}  words: {word_count(winner)}")
    for cand in CANDIDATES:
        print(f"  score {score(cand):5.2f}  gate={passes_gate(cand)}  {cand}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
