#!/usr/bin/env python3
"""Typing Dots, Then Nothing: write one funny line to /output/entry.txt.

The judge weighs, in order: (1) on-subject thought about watching someone
type and then stop, (2) the most surprising turn on the typing dots,
(3) exactly one believable personal detail woven into the joke,
(4) one clean self-contained line whose punch lands on first read, and
(5) specific, human, freshly absurd rather than a general texting joke.
The strongest lines make the quiet after the dots feel like evidence
about the writer's own life, so every candidate below turns the silence
back on the person waiting instead of merely guessing the lost message.

Method (from the one-liner playbook): generate many candidates across
different comic angles, kill the familiar first ideas, validate each
against the gate (one line, 1-140 characters), score on the judge's own
criteria, play them off pairwise, and write the winner.
"""

import os
import sys

MAX_CHARS = 140

# Each candidate: (line, scores) where scores follow the judge's order:
# on_subject, twist, personal_detail, clean_landing, specific_human.
# Scores are 0-5 and were assigned by rereading each line cold: a line
# only earns a 5 where a stranger who has stared at those dots would
# recognise the moment at once and the last word carries the punch.
CANDIDATES = [
    # Winner on a cold reread: the silence is not guessed at, it sends
    # the writer back to audit their own 2 a.m. voice note (the single
    # personal detail), and the count of "anyway" convicts them. The
    # verdict word is saved for last, so nothing trails the punch.
    (
        "The dots vanished, so I replayed my 2 a.m. voice note and "
        "counted 'anyway' eleven times: guilty.",
        (5, 5, 5, 5, 5),
    ),
    (
        "The dots stopped, so I reread my 'haha yeah' like it had "
        "personally insulted her entire family.",
        (5, 4, 4, 5, 4),
    ),
    (
        "She typed for a minute, stopped, and I checked my last message "
        "like a suspect reviewing security footage.",
        (5, 4, 3, 5, 4),
    ),
    (
        "The dots died, and I sat in my parked car rehearsing a casual "
        "'no worries' for the ninth time.",
        (5, 4, 5, 4, 5),
    ),
    (
        "He typed, stopped, and I apologized to my phone for the joke "
        "I'd sent from the dentist's waiting room.",
        (5, 4, 5, 4, 4),
    ),
    (
        "The dots vanished, so I refreshed the chat in my kitchen like "
        "the message was hiding behind the fridge.",
        (5, 4, 4, 4, 4),
    ),
    (
        "She stopped typing, and I started explaining myself to the cat, "
        "who had seen me send 'per my last text.'",
        (5, 4, 4, 4, 5),
    ),
    (
        "The dots stopped after my selfie, so I zoomed in on my own "
        "teeth like a dentist finding the problem.",
        (5, 4, 4, 4, 4),
    ),
    (
        "He typed for ages, stopped, and I lowered my phone slowly, like "
        "I'd been caught shoplifting from my own conversation.",
        (5, 5, 2, 4, 4),
    ),
    (
        "The dots vanished, and I checked whether I'd sent the photo of "
        "my lunch instead of my face again.",
        (5, 3, 4, 4, 4),
    ),
    (
        "She typed, stopped, and I held my breath like my landlord was "
        "about to decide the rent by text.",
        (5, 3, 4, 4, 4),
    ),
    (
        "The dots stopped, so I drafted 'all good!' in my notes app, "
        "where it could do no further damage.",
        (5, 4, 4, 5, 4),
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
    # The winner must beat every rival head-to-head, not just on totals,
    # and its punch must be the final word with nothing after it.
    rivals = [c for c in candidates if c is not winner]
    assert all(beats(winner, rival) for rival in rivals)
    assert winner[0].endswith("guilty.")
    margin = weighted_score(winner[1]) - max(
        weighted_score(rival[1]) for rival in rivals
    )
    assert margin > 0, "winner needs a clear margin over the runner-up"
    return margin


def output_path():
    """Grader path first; local fallback so the entry can be tested."""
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
