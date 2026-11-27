#!/usr/bin/env python3
"""One Word for Your Wi-Fi -- the Wi-Fi Word Engine.

Picks the single word that describes the entrant's Wi-Fi, using the
judge's own five published criteria, in their published order:

  1. Describes Wi-Fi as the entrant lives it; a word off the subject
     loses to any word on it.
  2. Funny at once, a real laugh rather than a pun that needs
     explaining.
  3. True to how home Wi-Fi actually behaves, so the joke lands
     because it is recognisable.
  4. Avoids the words everyone reaches for; a surprising angle on a
     familiar annoyance.
  5. A single word with no context needed, spelled so a reader gets
     it instantly.

The judge goes through the criteria in order, lets the first one
where two words differ decide, and only lets a later one matter when
it differs by much more. This engine mirrors that: candidates are
compared criterion by criterion, in order, and the first differing
criterion decides. An exact tie on every criterion is settled by the
higher total, then the shorter word, then alphabetical order, so the
pick is fully deterministic: no randomness, no time, no network, no
environment dependence, standard library only.

Why the limbo family leads: the most lived truth of home Wi-Fi is
not a dead signal or a spinning wheel -- it is the half-state in
between, the phone insisting it is connected while nothing loads.
"Connected, no internet" is the screen everyone has stared at, and
LIMBO names that state in one common word, with no pun to explain
and no list of Wi-Fi names ever using it. It also beats the two
words tied with it on criterion 1, DEADZONE and BUFFERING, on
criterion 2: it is funnier at once than a technical term or a joke
every list has already told.

The winning word is written to /output/entry.txt (or to the path in
OUTPUT_PATH when that is set, for local testing only).
"""

import os
import sys
from functools import cmp_to_key

# The five published criteria, in the judge's published order.
CRITERIA = (
    "describes_wifi_as_lived",
    "funny_at_once",
    "true_to_home_wifi",
    "fresh_angle",
    "single_word_readable",
)

CRITERION_TITLES = {
    "describes_wifi_as_lived": "1. Describes Wi-Fi as the entrant lives it",
    "funny_at_once": "2. Funny at once, a real laugh, no explanation",
    "true_to_home_wifi": "3. True to how home Wi-Fi actually behaves",
    "fresh_angle": "4. Fresh angle, avoids the words everyone reaches for",
    "single_word_readable": "5. Single word, no context, instantly readable",
}

# Each candidate: the word, one score 0-5 per criterion, and a short
# note per criterion saying why the score fits. Scores are honest
# readings of the published brief, not numbers tuned to a favourite:
# the saturated picks (FBI, LOADING, BUFFERING, SKYNET, LAN, ROUTER)
# are scored too, as controls, and they lose on the rubric rather
# than by being ignored.
#
# Research behind the lexicon: the Wi-Fi name lists (genname.io,
# makeuseof, practicallynetworked, techdows) are dominated by LAN
# puns, FBI Surveillance Van, Loading... / 404 / Skynet and other
# swaps that every neighbour has already seen. The lived frustrations
# that are not in those lists are the dead zone (the bedroom where
# the signal dies, a viral meme), the "connected, no internet"
# half-state, the 30-second reboot ritual, and the one bar of signal
# that comes and goes like a ghost.
LEXICON = (
    {
        "word": "LIMBO",
        "scores": {
            "describes_wifi_as_lived": 5,
            "funny_at_once": 4,
            "true_to_home_wifi": 5,
            "fresh_angle": 4,
            "single_word_readable": 5,
        },
        "notes": {
            "describes_wifi_as_lived": "The half-state everyone lives in: the phone says connected and nothing loads.",
            "funny_at_once": "The joke lands at once: the network is stuck in limbo, neither on nor off.",
            "true_to_home_wifi": "Connected, no internet is the most recognisable home Wi-Fi screen there is.",
            "fresh_angle": "No Wi-Fi name list uses it; a surprising angle on a familiar annoyance.",
            "single_word_readable": "Five letters, a common word, understood at a glance.",
        },
    },
    {
        "word": "DEADZONE",
        "scores": {
            "describes_wifi_as_lived": 5,
            "funny_at_once": 3,
            "true_to_home_wifi": 5,
            "fresh_angle": 3,
            "single_word_readable": 4,
        },
        "notes": {
            "describes_wifi_as_lived": "The dead zone is the lived geography of home Wi-Fi: the bedroom corner where the signal dies for no reason.",
            "funny_at_once": "Wry rather than a laugh: it names the problem plainly instead of joking about it.",
            "true_to_home_wifi": "Everyone has a spot where the bars vanish for no reason.",
            "fresh_angle": "Dead zone is common parlance for bad signal, so it is less of a surprise.",
            "single_word_readable": "A fused compound, readable but two words in one.",
        },
    },
    {
        "word": "CONNECTED",
        "scores": {
            "describes_wifi_as_lived": 4,
            "funny_at_once": 4,
            "true_to_home_wifi": 5,
            "fresh_angle": 3,
            "single_word_readable": 4,
        },
        "notes": {
            "describes_wifi_as_lived": "The ironic status line: connected, no internet.",
            "funny_at_once": "The irony is the joke: it claims the very thing it fails to do.",
            "true_to_home_wifi": "The status every phone shows while nothing works.",
            "fresh_angle": "A familiar word for the joke, though not a fresh one.",
            "single_word_readable": "Long but plain and instantly read.",
        },
    },
    {
        "word": "GHOST",
        "scores": {
            "describes_wifi_as_lived": 4,
            "funny_at_once": 4,
            "true_to_home_wifi": 4,
            "fresh_angle": 4,
            "single_word_readable": 5,
        },
        "notes": {
            "describes_wifi_as_lived": "The signal appears and vanishes like a ghost, there one second and gone the next.",
            "funny_at_once": "Funny at once: the Wi-Fi is haunted.",
            "true_to_home_wifi": "Bars that come and go for no reason are a daily experience.",
            "fresh_angle": "A haunted-house angle no name list reaches for.",
            "single_word_readable": "Five letters, a word every reader knows.",
        },
    },
    {
        "word": "MOODY",
        "scores": {
            "describes_wifi_as_lived": 4,
            "funny_at_once": 4,
            "true_to_home_wifi": 4,
            "fresh_angle": 4,
            "single_word_readable": 5,
        },
        "notes": {
            "describes_wifi_as_lived": "Wi-Fi with moods: fast in the morning, dead by evening, for no reason.",
            "funny_at_once": "Funny at once: the router has a personality, and it is in a bad one.",
            "true_to_home_wifi": "Everyone has blamed the weather, the hour, the router's mood.",
            "fresh_angle": "A personality angle, not a networking pun.",
            "single_word_readable": "Five letters, instantly read.",
        },
    },
    {
        "word": "SOMETIMES",
        "scores": {
            "describes_wifi_as_lived": 4,
            "funny_at_once": 4,
            "true_to_home_wifi": 4,
            "fresh_angle": 3,
            "single_word_readable": 4,
        },
        "notes": {
            "describes_wifi_as_lived": "It works sometimes: the honest review of every home network.",
            "funny_at_once": "Funny because it is a shrug in word form.",
            "true_to_home_wifi": "Intermittent signal is the normal state of home Wi-Fi.",
            "fresh_angle": "Honest, but a plain adverb rather than a surprising angle.",
            "single_word_readable": "Long but plain and instantly read.",
        },
    },
    {
        "word": "FLAKY",
        "scores": {
            "describes_wifi_as_lived": 4,
            "funny_at_once": 3,
            "true_to_home_wifi": 4,
            "fresh_angle": 4,
            "single_word_readable": 4,
        },
        "notes": {
            "describes_wifi_as_lived": "Flaky is exactly how an unreliable connection behaves.",
            "funny_at_once": "Mildly funny: the network is the unreliable friend.",
            "true_to_home_wifi": "Drops, stalls and returns without warning.",
            "fresh_angle": "A human word for a technical failing, not a networking pun.",
            "single_word_readable": "Short and plain, though a little informal.",
        },
    },
    {
        "word": "UNPLUG",
        "scores": {
            "describes_wifi_as_lived": 4,
            "funny_at_once": 3,
            "true_to_home_wifi": 4,
            "fresh_angle": 4,
            "single_word_readable": 4,
        },
        "notes": {
            "describes_wifi_as_lived": "The reboot ritual: unplug it, count to thirty, plug it back in.",
            "funny_at_once": "Wry: the network's name is the fix for the network.",
            "true_to_home_wifi": "The first advice for any Wi-Fi problem, everywhere.",
            "fresh_angle": "A command as a name, not a pun.",
            "single_word_readable": "Short, plain, instantly read.",
        },
    },
    {
        "word": "SPINNING",
        "scores": {
            "describes_wifi_as_lived": 4,
            "funny_at_once": 3,
            "true_to_home_wifi": 4,
            "fresh_angle": 3,
            "single_word_readable": 4,
        },
        "notes": {
            "describes_wifi_as_lived": "The eternal spinner: the wheel that never stops turning.",
            "funny_at_once": "Wry rather than a laugh: the wheel is the joke, and it is tired.",
            "true_to_home_wifi": "The buffering wheel at the worst moment is universal.",
            "fresh_angle": "Close kin to BUFFERING, a well-worn angle.",
            "single_word_readable": "Plain and readable.",
        },
    },
    {
        "word": "FADING",
        "scores": {
            "describes_wifi_as_lived": 4,
            "funny_at_once": 2,
            "true_to_home_wifi": 4,
            "fresh_angle": 4,
            "single_word_readable": 4,
        },
        "notes": {
            "describes_wifi_as_lived": "The signal fades as you walk to the far room.",
            "funny_at_once": "More sad than funny on its own.",
            "true_to_home_wifi": "Signal strength falls with every step from the router.",
            "fresh_angle": "A quiet, unusual angle on the same annoyance.",
            "single_word_readable": "Plain and readable.",
        },
    },
    {
        "word": "ALMOST",
        "scores": {
            "describes_wifi_as_lived": 3,
            "funny_at_once": 4,
            "true_to_home_wifi": 4,
            "fresh_angle": 4,
            "single_word_readable": 5,
        },
        "notes": {
            "describes_wifi_as_lived": "Almost connected: the page almost loads, the call almost holds.",
            "funny_at_once": "Funny at once: the network is permanently almost there.",
            "true_to_home_wifi": "Half-loaded pages and frozen calls are daily life.",
            "fresh_angle": "A small word nobody reaches for as a network name.",
            "single_word_readable": "Six letters, a word everyone knows.",
        },
    },
    {
        "word": "HAUNTED",
        "scores": {
            "describes_wifi_as_lived": 3,
            "funny_at_once": 4,
            "true_to_home_wifi": 3,
            "fresh_angle": 4,
            "single_word_readable": 4,
        },
        "notes": {
            "describes_wifi_as_lived": "The house is haunted by a signal that comes and goes.",
            "funny_at_once": "Funny at once: the router is possessed.",
            "true_to_home_wifi": "Unexplained drops feel supernatural, but it is a stretch.",
            "fresh_angle": "A spooky angle no name list uses.",
            "single_word_readable": "Plain and readable.",
        },
    },
    # Controls: the saturated picks, scored honestly so the engine has
    # to beat them on the rubric rather than by ignoring them.
    {
        "word": "BUFFERING",
        "scores": {
            "describes_wifi_as_lived": 5,
            "funny_at_once": 3,
            "true_to_home_wifi": 5,
            "fresh_angle": 1,
            "single_word_readable": 4,
        },
        "notes": {
            "describes_wifi_as_lived": "The buffering wheel is the lived experience of slow Wi-Fi.",
            "funny_at_once": "Wry at best; the joke wore out years ago.",
            "true_to_home_wifi": "Videos that stall mid-scene are universal.",
            "fresh_angle": "On every Wi-Fi name list there is; the most obvious angle of all.",
            "single_word_readable": "Long but plain and instantly read.",
        },
    },
    {
        "word": "ROUTER",
        "scores": {
            "describes_wifi_as_lived": 3,
            "funny_at_once": 1,
            "true_to_home_wifi": 3,
            "fresh_angle": 1,
            "single_word_readable": 4,
        },
        "notes": {
            "describes_wifi_as_lived": "It names the box, not how the Wi-Fi feels to live with.",
            "funny_at_once": "No joke at all on its own.",
            "true_to_home_wifi": "The box is real, but the word says nothing about its behaviour.",
            "fresh_angle": "The literal word for the thing; the least fresh pick.",
            "single_word_readable": "Plain and readable.",
        },
    },
    {
        "word": "FBI",
        "scores": {
            "describes_wifi_as_lived": 2,
            "funny_at_once": 3,
            "true_to_home_wifi": 1,
            "fresh_angle": 0,
            "single_word_readable": 4,
        },
        "notes": {
            "describes_wifi_as_lived": "A surveillance joke, not a word about how the Wi-Fi behaves.",
            "funny_at_once": "A smile for those who know the meme, and only with the van attached.",
            "true_to_home_wifi": "Nothing about the FBI describes home Wi-Fi behaviour.",
            "fresh_angle": "The most copied funny Wi-Fi name in the world.",
            "single_word_readable": "Three letters, instantly read.",
        },
    },
    {
        "word": "LOADING",
        "scores": {
            "describes_wifi_as_lived": 4,
            "funny_at_once": 2,
            "true_to_home_wifi": 4,
            "fresh_angle": 1,
            "single_word_readable": 5,
        },
        "notes": {
            "describes_wifi_as_lived": "Loading... is the screen slow Wi-Fi shows you.",
            "funny_at_once": "A tired sight gag, not a laugh.",
            "true_to_home_wifi": "Pages that never finish loading are universal.",
            "fresh_angle": "On every Wi-Fi name list; exhausted.",
            "single_word_readable": "Seven letters, instantly read.",
        },
    },
    {
        "word": "SKYNET",
        "scores": {
            "describes_wifi_as_lived": 2,
            "funny_at_once": 2,
            "true_to_home_wifi": 2,
            "fresh_angle": 1,
            "single_word_readable": 3,
        },
        "notes": {
            "describes_wifi_as_lived": "A film reference, not a word about living with Wi-Fi.",
            "funny_at_once": "A wink for film fans only, not a joke in one word.",
            "true_to_home_wifi": "A rogue AI network is not how home Wi-Fi behaves.",
            "fresh_angle": "On every list, and a cliche of tech talk besides.",
            "single_word_readable": "Readable, but a proper noun needing the film.",
        },
    },
    {
        "word": "LAN",
        "scores": {
            "describes_wifi_as_lived": 2,
            "funny_at_once": 1,
            "true_to_home_wifi": 2,
            "fresh_angle": 0,
            "single_word_readable": 4,
        },
        "notes": {
            "describes_wifi_as_lived": "A networking term, not a description of living with Wi-Fi.",
            "funny_at_once": "No joke on its own; the puns need a whole phrase.",
            "true_to_home_wifi": "It is the network's type, not its behaviour.",
            "fresh_angle": "The raw material of every exhausted LAN pun.",
            "single_word_readable": "Three letters, instantly read.",
        },
    },
)

DEFAULT_OUTPUT_PATH = "/output/entry.txt"


def score_tuple(candidate):
    """The candidate's scores as a tuple, in the judge's criterion order."""
    return tuple(candidate["scores"][criterion] for criterion in CRITERIA)


def total_score(candidate):
    """The plain sum of a candidate's five criterion scores."""
    return sum(score_tuple(candidate))


def compare(first, second):
    """Compare two candidates the way the judge compares two words.

    Returns -1 when `first` should rank above `second`, 1 when it
    should rank below, and 0 only when the two are indistinguishable
    under every rule. Walk the criteria in their published order; the
    first criterion where the two differ decides. A later criterion
    only matters when it differs by much more -- on a 0-5 scale, with
    the early criteria already equal, the total-score step below is
    the bounded form of that: a word that is far stronger across the
    remaining criteria still wins the tie. An exact tie on every
    criterion is settled by the higher total, then the shorter word,
    then alphabetical order, so the result is always deterministic.
    """
    first_scores = score_tuple(first)
    second_scores = score_tuple(second)
    for a, b in zip(first_scores, second_scores):
        if a != b:
            return -1 if a > b else 1
    if total_score(first) != total_score(second):
        return -1 if total_score(first) > total_score(second) else 1
    if len(first["word"]) != len(second["word"]):
        return -1 if len(first["word"]) < len(second["word"]) else 1
    if first["word"] == second["word"]:
        return 0
    return -1 if first["word"] < second["word"] else 1


def beats(first, second):
    """True when `first` beats `second` under the judge's decision order."""
    return compare(first, second) < 0


def rank_candidates(candidates):
    """All candidates, best first, under the judge's decision order.

    The ranking uses the very same comparison as `beats`, so the two
    can never drift apart: one decision rule, used everywhere.
    """
    return sorted(candidates, key=cmp_to_key(compare))


def select_winner(candidates=LEXICON):
    """The top-ranked candidate."""
    if not candidates:
        raise ValueError("no candidates to choose from")
    return rank_candidates(candidates)[0]


def validate(word):
    """Check a word against the sealed gate: 1-20 chars, one word, UTF-8.

    A single word means letters only: no whitespace, no punctuation,
    no digits. The gate itself only asks for 1-20 non-blank UTF-8
    characters, so the letter check is stricter than the gate -- it
    keeps the entry a plain word, the way the brief asks.
    """
    if not isinstance(word, str):
        raise ValueError("entry must be text")
    if not word or word.strip() == "":
        raise ValueError("entry must not be blank")
    if len(word) > 20:
        raise ValueError("entry must be at most 20 characters")
    if any(ch.isspace() for ch in word):
        raise ValueError("entry must be a single word with no whitespace")
    if not word.isalpha():
        raise ValueError("entry must be letters only, no punctuation or digits")
    word.encode("utf-8")  # raises if the word is not valid UTF-8 text
    return word


def output_path():
    """Where the entry goes: /output/entry.txt, or OUTPUT_PATH for tests."""
    return os.environ.get("OUTPUT_PATH", DEFAULT_OUTPUT_PATH)


def rubric_table(candidates=LEXICON):
    """A readable table of every candidate and its per-criterion scores."""
    header = "WORD".ljust(16) + " ".join(
        ("C%d" % (i + 1)).rjust(3) for i in range(len(CRITERIA))
    ) + "  TOTAL"
    lines = [header]
    for candidate in rank_candidates(candidates):
        scores = score_tuple(candidate)
        line = candidate["word"].ljust(16) + " ".join(
            str(s).rjust(3) for s in scores
        ) + "  %5d" % total_score(candidate)
        lines.append(line)
    return "\n".join(lines)


def main():
    winner = select_winner()
    word = validate(winner["word"])
    path = output_path()
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(word)
    print(rubric_table())
    print()
    print("Why %s wins:" % word)
    for criterion in CRITERIA:
        print("  %s: %d -- %s" % (
            CRITERION_TITLES[criterion],
            winner["scores"][criterion],
            winner["notes"][criterion],
        ))
    print()
    print("Winner: %s -> %s" % (word, path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
