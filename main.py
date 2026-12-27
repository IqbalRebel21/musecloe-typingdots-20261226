#!/usr/bin/env python3
"""Typing Dots, Then Nothing: write one funny line to entry.txt.

The line is written under $MAKEFUN_OUTPUT_DIR when the grader sets it,
with /output only as a fallback.

The judge weighs, in order: (1) on-subject thought about watching
someone type and then stop, (2) the most surprising turn on the typing
dots, (3) exactly one believable personal detail woven into the joke,
(4) one clean self-contained line whose punch lands on first read, and
(5) specific, human, freshly absurd rather than a general texting joke.

Round history drives this final version. Round 1 ranked 22/1447 with
the self-audit alone: the dots vanish, the writer replays their own
2 a.m. voice note, counts "anyway" eleven times, and lands on the
verdict "guilty". Round 2 added a second personal beat (drafting
"sorry, ignore me" and leaving it unsent) and stretched to 137
characters; it fell to 398/2212. That addition is proven harmful: it
breaks the exactly-one-detail criterion and dilutes the landing.

So the final keeps the proven round-1 core untouched and polishes only
the punch. The second turn is a self-verdict with no new detail: after
the audit, the writer defects and sides with the dots. The punch word
is the last word, it callbacks the subject instead of the generic
label "guilty", and at 110 characters the line stays far shorter than
the round-2 version.
"""

import os
import sys

MAX_CHARS = 140

# Each candidate: (line, scores) where scores follow the judge's order:
# on_subject, twist, personal_detail, clean_landing, specific_human.
# Scores are 0-5, assigned by rereading each line cold and calibrated
# against the real round results: round 1's audit earned its rank,
# round 2's extra detail is scored down on criteria 3 and 4 exactly
# where the rank collapse says it hurt.
CANDIDATES = [
    # Final winner: round-1 core, punch polished only. "Sided with the
    # dots" is a second turn (the victim defects to the dots' side)
    # that adds no new personal detail, and the final word callbacks
    # the subject. Landing scores 4, not 5: at 110 characters it is a
    # clause longer than round 1's colon snap, an honest trade for the
    # stronger twist.
    (
        "The dots vanished, so I replayed my 2 a.m. voice note, "
        "counted 'anyway' eleven times, and sided with the dots.",
        (5, 5, 5, 4, 5),
    ),
    # Closest rival: same siding verdict, clearer logic, but the punch
    # word "too" is a weak mirror ending next to the noun "dots".
    (
        "The dots vanished, so I replayed my 2 a.m. voice note, "
        "counted 'anyway' eleven times: I'd have stopped too.",
        (5, 5, 5, 4, 4),
    ),
    # Round-1 line, the proven rival to beat (22/1447). Cleanest
    # landing of the pool, but "guilty" is a generic verdict label
    # that never callbacks the dots.
    (
        "The dots vanished, so I replayed my 2 a.m. voice note and "
        "counted 'anyway' eleven times: guilty.",
        (5, 4, 5, 5, 4),
    ),
    # Minimal polish of round 1: "me" is more personal than "guilty",
    # but it is the same plain verdict with no new turn.
    (
        "The dots vanished, so I replayed my 2 a.m. voice note and "
        "counted 'anyway' eleven times. Verdict: me.",
        (5, 4, 5, 5, 5),
    ),
    # Siding verdict stated plainly; clean, but as flat a label as
    # "guilty" and without the defection image.
    (
        "The dots vanished, so I replayed my 2 a.m. voice note and "
        "counted 'anyway' eleven times. The dots were right.",
        (5, 4, 5, 5, 4),
    ),
    # Crime-frame verdicts: punch lands, but the metaphor is stock and
    # pulls focus away from the dots.
    (
        "The dots vanished, so I replayed my 2 a.m. voice note, "
        "counted 'anyway' eleven times, and found the culprit: me.",
        (5, 4, 5, 5, 4),
    ),
    (
        "The dots vanished, so I replayed my 2 a.m. voice note, "
        "counted 'anyway' eleven times, and convicted myself.",
        (5, 4, 5, 5, 4),
    ),
    # Softer siding: understanding the dots is empathy, not betrayal,
    # so the turn surprises less.
    (
        "The dots vanished, so I replayed my 2 a.m. voice note, "
        "counted 'anyway' eleven times, and understood the dots.",
        (5, 4, 5, 5, 4),
    ),
    # Round-2 line (398/2212), kept as the cautionary rival: the
    # mirrored unsent ending is a real twist, but the drafted apology
    # is a second personal detail and 137 characters dilutes the
    # landing. Scored down on exactly those criteria.
    (
        "The dots vanished, so I replayed my 2 a.m. voice note, "
        "counted 'anyway' eleven times, typed 'sorry, ignore me,' "
        "and left mine unsent too.",
        (5, 5, 2, 3, 5),
    ),
]

# Judge order matters: earlier criteria break ties before later ones,
# so weight them in descending order rather than summing flatly.
WEIGHTS = (16, 8, 4, 2, 1)


def validate(line):
    """Gate: UTF-8 text, one line, 1-140 characters, not only space."""
    if not isinstance(line, str):
        return False
    if line != line.strip() or not line:
        return False
    if "\n" in line or "\r" in line or "\t" in line:
        return False
    if not 1 <= len(line) <= MAX_CHARS:
        return False
    try:
        line.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def weighted_score(scores):
    return sum(score * weight for score, weight in zip(scores, WEIGHTS))


def beats(a, b):
    """Pairwise verdict: weighted judge score, then the smaller text."""
    score_a, score_b = weighted_score(a[1]), weighted_score(b[1])
    if score_a != score_b:
        return score_a > score_b
    return len(a[0].encode("utf-8")) < len(b[0].encode("utf-8"))


def pick_winner(candidates):
    valid = [c for c in candidates if validate(c[0])]
    if not valid:
        raise ValueError("no candidate passes the gate")
    # Round-robin pairwise play, mirroring the judge's comparisons.
    wins = {id(c): 0 for c in valid}
    for i, a in enumerate(valid):
        for b in valid[i + 1:]:
            if beats(a, b):
                wins[id(a)] += 1
            else:
                wins[id(b)] += 1
    return max(valid, key=lambda c: (wins[id(c)], weighted_score(c[1])))


# Phrases that would smuggle in a second personal beat after the
# voice-note audit -- the exact round-2 mistake. The final winner must
# contain none of them; its second turn is a verdict, not a new detail.
SECOND_DETAIL_MARKERS = (
    "sorry, ignore me",
    "unsent",
    "drafted",
    "typed '",
    "apologized",
    "deleted my",
    "notes app",
    "practiced",
    "rehearsed",
)

# Landing guard learned from round 2: its 137 characters sat near the
# 140 gate and read diluted. The final stays well clear of that zone.
MAX_FINAL_CHARS = 115


def audit(candidates, winner):
    """Self-checks mirroring the gate and the judge's first criteria."""
    lines = [c[0] for c in candidates]
    assert len(lines) == len(set(lines)), "candidates must be unique"
    assert all(validate(line) for line in lines), "every candidate gated"
    assert all("http" not in line and "@" not in line for line in lines)
    # On-subject: every line names the dots or the stopped typing.
    assert all(
        "dots" in line or "typed" in line or "typing" in line
        for line in lines
    ), "every candidate must stay on the typing-dots moment"
    # The winner must beat every rival head-to-head, not just on
    # totals -- including the proven round-1 line and the round-2
    # line whose extra detail sank it.
    rivals = [c for c in candidates if c is not winner]
    assert all(beats(winner, rival) for rival in rivals)
    round1 = next(c for c in candidates if c[0].endswith(": guilty."))
    round2 = next(c for c in candidates if "unsent too" in c[0])
    assert beats(winner, round1), "final must beat the round-1 line"
    assert beats(winner, round2), "final must beat the round-2 line"
    # Proven core preserved, punch is the final word, and the harmful
    # round-2 additions stay out: no second personal detail.
    assert "2 a.m. voice note" in winner[0]
    assert "'anyway' eleven times" in winner[0]
    assert winner[0].endswith("sided with the dots.")
    assert len(winner[0]) < len(round2[0]), "final shorter than round 2"
    assert len(winner[0]) <= MAX_FINAL_CHARS, "landing guard: stay short"
    # Exactly one personal detail: the voice-note audit cluster is
    # present once, and no second-beat marker rides along after it.
    assert winner[0].count("voice note") == 1
    assert winner[0].count("eleven times") == 1
    leaked = [m for m in SECOND_DETAIL_MARKERS if m in winner[0]]
    assert not leaked, f"second personal detail leaked in: {leaked}"
    margin = weighted_score(winner[1]) - max(
        weighted_score(rival[1]) for rival in rivals
    )
    assert margin > 0, "winner needs a clear margin over the runner-up"
    return margin


def output_path():
    """$MAKEFUN_OUTPUT_DIR/entry.txt first; /output only as fallback."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        return os.path.join(out_dir, "entry.txt")
    if os.path.isdir("/output") and os.access("/output", os.W_OK):
        return "/output/entry.txt"
    local = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
    os.makedirs(local, exist_ok=True)
    return os.path.join(local, "entry.txt")


def main():
    chosen = pick_winner(CANDIDATES)
    winner = chosen[0]
    assert validate(winner), "winner must pass the gate"
    margin = audit(CANDIDATES, chosen)
    path = output_path()
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(winner + "\n")
    print(winner)
    print(
        f"({len(winner)} characters, {len(CANDIDATES)} candidates, "
        f"margin {margin}, written to {path})",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
