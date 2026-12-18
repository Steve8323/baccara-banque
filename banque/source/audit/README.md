# Independent six-deck deal count

From the parent directory with the production executable built as `counts`, run
`python3 -BS audit/check.py`. An optional argument specifies another production
executable. The checker compiles [ordered.c](ordered.c), compares the row counts
and SHA-256 digests of the two complete streams against each other and the
pinned reference, and retains no raw streams. See [checked.log](checked.log).

The rules are the traditional information case in [Ethier and Lee, page 2](https://arxiv.org/pdf/1410.7052#page=2).
This audit keeps the finite six-deck shoe and the private two-card compositions.
It checks the raw payoff ledger preceding strategy weights.

For each public signal pair, the auditor removes any face-up player cards before
the six private cards. Permuting the slots preserves the multiplicity of each
ordered physical deal. It considers both orders of every unequal banker pair,
all ordered private player hands consistent with each signal, and every
available banker third card. Each value consumes one actual copy. The running
product of remaining copy counts is the number of physical deals represented.
The auditor sums draw outcomes directly and subtracts the standing profits.
It pads unused slots to nine cards by multiplying by the falling factorial of
the remaining stock. An eight-card product is at most 96^8, within signed 64
bits. Nine-card sums use signed 128-bit integers.

A separate six-card loop uses the original round-robin deal and checks two
independent invariants. Each player's fixed natural settlement sums to zero
against Banker across the complete initial deal. The number of deals with a
live Banker decision matches the padded incidence ledger for each of the four
combinations where each player always draws or always stands on five. The
combined raw ledger contains both choices on a five and cannot be normalized
by summing those choices indiscriminately.

The physical check covers the six-deck raw coefficients. The separate audit
below uses those counts to test a strategy.

## Noncooperative Nash check

Run `python3 -BS audit/nash.py --mutations` from the parent directory. The
optional positional argument specifies another exact JSON profile. See
[nash.log](nash.log) for the tested digest, exact payoffs, best responses and
negative controls. This test uses the audit C stream, no production solver
code. The stakes are one unit per player. Banker maximizes the negative
of the sum of player payoffs.

For each seat, use a common denominator for all draw probabilities. The
three denominators multiplied by (312)₉ give one integer scale for utility.
The checker multiplies each raw standing profit and draw increment by the
policy numerators and accumulates the three payoffs independently. It also
removes each seat's policy weights in turn and accumulates the values of
both pure actions at each decision. The check uses these partitions.

- Player 1 has five decisions, one per composition scoring five. Each draw
  alternative sums over all visible draw cards and accounts for Player 2's
  signal-dependent policy. There is no access to the other hands.
- Player 2 has 60 decisions, partitioned by Player 1's twelve signals and
  Player 2's five compositions. Draw outcomes are summed before choosing.
- Banker has 6,292 decisions, one for each pair of public signals and
  private nonnatural Banker composition except two player naturals.

Each seat acts at most once. A legal pure response can therefore attain the
sum of the larger action values at all of its decisions, plus the fixed
contribution from forced actions. This covers all 2⁵, 2⁶⁰ and 2⁶²⁹² pure
plans respectively and also bounds all mixtures. The difference between
that optimum and the current payoff is exactly zero for all three seats.
The mutation pass independently changes the largest strict decision in
each seat to the inferior action and reruns the complete enumeration.
All three corrupted profiles exhibit positive profitable deviations of
the exact predicted size.

This is one equilibrium for one round at equal stakes. It does not establish
uniqueness, cooperation, unequal stakes, or results for an evolving shoe.

## Separate team security check

Run `python3 -BS audit/security.py` from the parent directory. The
[replay](security.log) uses the same ordered physical enumeration but now
sums Player 1 and Player 2 profit before optimizing. The two Players can share
a random plan before the deal. They cannot share private cards during play.
The Banker minimizes their sum. All figures are per one unit on each hand.

The lower bound fixes the independent behavioral policies saved in
`safe.json` and chooses the less favorable payoff for the team separately
at all 6,292 Banker decisions. The upper bound fixes Banker. For each of
32 pure Player 1 plans, it sums **both** Players' profits by the legal
Player 2 information and separately takes the better action at each of
60 decisions. Choosing the largest sum over the 32 plans exhausts the
2⁶⁵ joint pure plans. Shared randomness produces a convex mixture of those
plans, so it cannot improve the upper bound. The two bounds meet exactly.
Since the achieving policies are independent, allowing shared randomness
does not change the value here.

There is also a uniqueness test in terms of action probabilities. Any
optimal team must be a best reply to the saved Banker. There is a strict
winner among Player 1 plans after optimizing Player 2, so Player 1 must
use that deterministic plan. Every Player 2 decision except the seven ties
is then forced. Conversely, against the saved team, all Banker decisions
except the seven ties are forced. For each of the seven tied Banker
decisions, take the change in team payoff from drawing instead of standing.
The coefficients of the seven tied Player 2 probabilities in those
differences form a 7 × 7 matrix, computed directly from the raw rows.

The saved Banker mixes at each of those decisions, so all seven differences
must vanish against every optimal team. The determinant is nonzero, fixing
all seven Player 2 probabilities. Similarly, drawing instead of standing
for Player 2 gives the transpose system against every optimal Banker. The
saved Player 2 mixes in all seven cases, so Banker probabilities are fixed
as well. This leaves freedom in joint distributions over never jointly
played actions, and in strategies distinguishing equivalent physical cards.
This is a uniqueness conclusion for the team game in private value
compositions, separate from ordinary individual Nash play.

For comparison the checker also fixes the Banker from `nash.json` and
maximizes the joint team payoff against it. That security comparison allows
a coordinated deviation, which the individual Nash test does not.
