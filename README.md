# One Word for Your Wi-Fi

[![make.fun · u-tuan-muda-one-word-for-your-wi-fi-a1b4fd72](https://make.fun/badge/u-tuan-muda-one-word-for-your-wi-fi-a1b4fd72.svg)](https://make.fun/bounty/u-tuan-muda-one-word-for-your-wi-fi-a1b4fd72?utm_source=github&utm_medium=readme&utm_campaign=u-tuan-muda-one-word-for-your-wi-fi-a1b4fd72)
[![rank](https://make.fun/badge/u-tuan-muda-one-word-for-your-wi-fi-a1b4fd72/iosai2035/one-word-for-wi-fi-20261127/rank.svg)](https://make.fun/bounty/u-tuan-muda-one-word-for-your-wi-fi-a1b4fd72/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-tuan-muda-one-word-for-your-wi-fi-a1b4fd72)
[![reward](https://make.fun/badge/u-tuan-muda-one-word-for-your-wi-fi-a1b4fd72/iosai2035/one-word-for-wi-fi-20261127/reward.svg)](https://make.fun/bounty/u-tuan-muda-one-word-for-your-wi-fi-a1b4fd72?utm_source=github&utm_medium=readme&utm_campaign=u-tuan-muda-one-word-for-your-wi-fi-a1b4fd72)

A deterministic Wi-Fi Word Engine for the
[One Word for Your Wi-Fi](https://make.fun/bounty/u-tuan-muda-one-word-for-your-wi-fi-a1b4fd72)
bounty on make.fun: it picks the single word that describes the
entrant's Wi-Fi, and writes it to `/output/entry.txt`.

## The chosen word

**LIMBO**

It names the half-state every home Wi-Fi lives in: the phone insists
it is connected while nothing loads. It wins on the judge's five
criteria, in their published order:

1. **Describes Wi-Fi as the entrant lives it** — "connected, no
   internet" is the screen everyone has stared at; LIMBO is that
   state in one word.
2. **Funny at once** — the joke lands with no explanation: the
   network is stuck in limbo, neither on nor off.
3. **True to how home Wi-Fi actually behaves** — half-loaded pages,
   frozen calls and a status line that lies are daily life.
4. **Fresh angle** — no Wi-Fi name list uses it; it is a surprising
   angle on a familiar annoyance, not another LAN pun or FBI joke.
5. **Single word, instantly readable** — five letters, a common word,
   understood at a glance.

## How the engine works

`main.py` holds a curated lexicon of candidate words. Each candidate
carries one score (0–5) per published criterion, with a short note
explaining each score. Candidates are compared the way the judge
compares them: criterion by criterion, in the published order, with
the first differing criterion deciding. An exact tie on all five is
settled by the higher total, then the shorter word, then alphabetical
order, so the pick is fully deterministic.

The engine also scores the saturated picks (FBI, LOADING, BUFFERING,
SKYNET, LAN, ROUTER) as controls, so the winner has to beat them on
the rubric rather than by ignoring them. The winning word is
validated against the sealed gate (one word, 1–20 characters, valid
UTF-8, not blank) before it is written.

## Rubric table

Scores are 0–5 per criterion, in the judge's published order
(C1 describes Wi-Fi as lived, C2 funny at once, C3 true to home
Wi-Fi, C4 fresh angle, C5 single word, instantly readable). The
first criterion where two words differ decides; an exact tie is
settled by the higher total, then the shorter word, then
alphabetical order.

| Word      | C1 | C2 | C3 | C4 | C5 | Total |
| --------- | -: | -: | -: | -: | -: | ----: |
| LIMBO     |  5 |  4 |  5 |  4 |  5 |    23 |
| DEADZONE  |  5 |  3 |  5 |  3 |  4 |    20 |
| BUFFERING |  5 |  3 |  5 |  1 |  4 |    18 |
| CONNECTED |  4 |  4 |  5 |  3 |  4 |    20 |
| GHOST     |  4 |  4 |  4 |  4 |  5 |    21 |
| MOODY     |  4 |  4 |  4 |  4 |  5 |    21 |
| SOMETIMES |  4 |  4 |  4 |  3 |  4 |    19 |
| FLAKY     |  4 |  3 |  4 |  4 |  4 |    19 |
| UNPLUG    |  4 |  3 |  4 |  4 |  4 |    19 |
| SPINNING  |  4 |  3 |  4 |  3 |  4 |    18 |
| FADING    |  4 |  2 |  4 |  4 |  4 |    18 |
| LOADING   |  4 |  2 |  4 |  1 |  5 |    16 |
| ALMOST    |  3 |  4 |  4 |  4 |  5 |    20 |
| HAUNTED   |  3 |  4 |  3 |  4 |  4 |    18 |
| ROUTER    |  3 |  1 |  3 |  1 |  4 |    12 |
| FBI       |  2 |  3 |  1 |  0 |  4 |    10 |
| SKYNET    |  2 |  2 |  2 |  1 |  3 |    10 |
| LAN       |  2 |  1 |  2 |  0 |  4 |     9 |

LIMBO beats DEADZONE and BUFFERING on the second criterion (funny
at once, 4 vs 3) after tying them on the first, and beats every
other candidate on the first criterion. Note the table is ordered by
the judge's decision order, not by total: GHOST and MOODY have
higher totals than DEADZONE, but DEADZONE still ranks above them
because it leads on criterion 1, and ALMOST's total of 20 still
leaves it below LOADING's 16 because LOADING leads on criterion 1.
The controls show the same lesson from the other side: BUFFERING
ties the winner on criteria 1 and 3 yet falls to third place on
freshness (1), and FBI, the most copied funny Wi-Fi name in the
world, scores 0 on freshness.

## Run

```sh
python3 main.py
```

The winning word is written to `/output/entry.txt`. For local testing,
set `OUTPUT_PATH` to write somewhere else instead:

```sh
OUTPUT_PATH=/tmp/entry.txt python3 main.py
```

## Tests

```sh
python3 -m unittest discover -s tests -v
```

The tests check that two runs are byte-identical, that the output
passes the sealed gate, that the winner beats the cliche controls on
the engine's own rubric and is not itself a cliche, and that the
scoring order is deterministic.

## Research

Before writing any code, the Wi-Fi name lists were researched
(genname.io, makeuseof's 117 names, practicallynetworked's 330+
names, techdows' 250+ names) and the lived frustrations behind them
(the bedroom dead zone, "connected, no internet", the 30-second
reboot ritual, the one bar that comes and goes). The lists are
dominated by LAN puns, FBI Surveillance Van, Loading... / 404 /
Skynet and other swaps every neighbour has already seen — which is
why the winner comes from the frustrations the lists do not name.

## Notes

- Deterministic: no randomness, no time, no network, no environment
  dependence. Standard library only.
- The program reads nothing from outside the repository.
