# What Banker can force against a team in baccara banque

With six physical decks, equal stakes, traditional information and one complete coup, Banker can guarantee an expected net that rounds to **0.853518003855% of the combined stakes** against two Players who cooperate. The Players can hold Banker to exactly that value using only independent private randomness. Both claims concern the rules below and rest on computer-assisted proofs in exact rational arithmetic.

## The puzzle

The same rules admit a verified three-way Nash equilibrium, in which no one gains by changing strategy alone. That leaves a coordinated attack open.

| Equal stakes | Banker's expected net / total staked |
|---|---:|
| All three act in their individual interest at the exhibited Nash equilibrium | +0.870432468816% |
| Keep that Banker strategy while the Players cooperate optimally against it | +0.823121258287% |
| Banker defends against all team plans, and the team plays optimally | +0.853518003855% |

Against the worst team response, the security strategy recovers **3.039675 basis points** of combined stake compared with the Nash Banker strategy. In either solution a single hand can lose. This analysis gives no casino profit guarantee.

## The rules

* Play starts from a fresh uniform shuffle of 312 cards. Each seat gets two private cards without replacement. Tens and faces count zero, aces one, and scores are sums modulo ten. Each seat can use both of its cards.
* A two-card 8 or 9 is natural. A Banker natural settles both hands immediately. A Player natural against a nonnatural Banker wins and is out of further play. If both Players are natural the deal ends. The public signal for a Player natural is simply N.
* Player 1 then Player 2 draw once on 0–4, stand on 6–7 and choose on 5. Player 1 receives no advance signal about Player 2, even when Player 2 is natural. Each exposes the third card if drawn, and otherwise signals stand (S) or natural. **Player 2 observes the first signal before choosing.**
* Banker sees both signals and may draw once or stand on any nonnatural total. One Banker hand plays against both live hands. High score wins, ties push, and even stakes are paid without commission.
* For team security, the Players maximize their joint net. They may preselect a private random plan independent of the deal. There is no exchange of live private cards and no extra messages. For Nash, each Player maximizes their own expected net and Banker maximizes the negative sum.

[Ethier and Lee, pp. 2–4 and 21](https://arxiv.org/pdf/1410.7052#page=2) describe the traditional signal and the difficulties with an earlier Nash calculation. Their [2015 analysis](https://www.mdpi.com/2073-4336/6/2/57) solves a simplified game with replacement in which Player 2 ignores the signal. The calculation here retains the signal, card removal and individual two-card compositions.

## One free choice per participant

In any deal, each participant makes at most one free choice. Correlations between several decisions of one person therefore never affect payoffs. Only correlations between the two Players can matter.

This collapses both sides of the contest for strategies indexed by point values and public signals. Against a fixed Banker strategy of that kind, the team's best value-based reply is found by trying Player 1's 32 pure tables and letting Player 2 answer each one decision by decision. Against a fixed lottery over value-based team plans, Banker's best value-based reply is found by minimizing separately at each Banker decision. Against an arbitrary label-sensitive opponent, that search is not justified. The label argument in the proof extends both bounds to arbitrary deviations against a value-only opponent. A Banker strategy and a team plan whose two bounds agree as exact rationals pin down the value.

## Proof

### Decisions and deal counts

Order the five private two-card compositions scoring 5 as 05, 14, 23, 69, 78. Let x be Player 1's five draw probabilities. Let y[s] be Player 2's five probabilities after signal s. The twelve signals, in order, are the ten point values of a third card, then stand, then natural. A natural is flagged without revealing which score. Let z[s,t,j] be Banker's draw probability after signals s and t with private pair j, where the 44 unordered pairs with total below 8 are in lexicographic order and the two-natural signal pair is omitted. For strategies indexed by point values and public signals, this gives 5, 60 and 44 × 143 = 6,292 decisions, and 2^65 joint pure Player plans.

Draw nine physical cards, using only a prefix if the round ends earlier. The common sample size is given below.

    N = (312)₉ = 24935558376190439577600.

Each unequal private pair has two orders. When values are consumed, each card contributes its remaining multiplicity. A stopped prefix of length k has (312−k) falling (9−k) completions. For either Player, the payoff on the event that this Player or Banker starts natural has zero unconditional sum, because interchanging their private pairs preserves the event and reverses the payoff. These fixed terms are omitted after summing, and the full denominator is kept. When only one Player is natural, the other's live action still counts.

Two programs produce the counts. [counts.c](source/counts.c) sums over unordered hidden pairs first. [audit/ordered.c](source/audit/ordered.c) removes visible third cards first, loops over ordered hidden hands and explicitly sums all available Banker draws. An independent round-robin six-card loop checks the natural sums and incidence totals. Both implementations emit exactly the same 197,472 nonzero rows according to their pinned SHA-256, in the format below.

    s t j i k   e1 e2 d1 d2

Here i and k are 1-based composition indices on five, or zero for a forced event. Each e is a Player's counted net when Banker stands, and each d is the change on a Banker draw. The row contributes e + z[s,t,j] d times the two Players' reach factors. A factor is 1 for a forced event, the corresponding draw probability for a visible third card, or its complement for a stand on five. For a correlated strategy, use the expectation of the product over the shared plan.

### Point values suffice

A strategy could in principle react to suit, picture rank, copy or the order of the initial cards.

Generate the sequence of point values without replacement. Independently, for each value v, choose a uniform injection from the nine physical deal slots into the copies of v, of which there are at least 24. Use the corresponding label wherever v occurs. Independently randomize the order of each unordered initial pair with a fair coin. This has the original law. Given any ordered point sequence, the encountered copies of each value are uniformly distinct.

Fix the injection seeds, order coins and any decision coins before considering a deviation. An actor's own labeled initial cards and visible third-card labels then become functions only of their own value pair and the public signals. The slots they see are determined by the deal order and the signals. No hidden score or future card is an input. A label-sensitive deviation against a value-only profile is therefore an average of pure value-based deviations. The argument applies jointly to a team, even one using a common random seed, and to a deviating Banker. An exact response bound over the value tables thus covers every such distinction.

### Two matching bounds

Give the Players stakes a, b > 0. Let U be their total net with those weights divided by a+b. Banker maximizes −U.

Fix a z indexed by point values and public signals. Evaluate a pure value-based x by summing all hidden states and then taking the better team action at each of the 60 Player 2 decisions. The maximum over the 32 values of x is the maximum over all 2^65 joint pure value-based plans. A shared lottery over such plans cannot raise it. By the preceding section, the bound covers arbitrary team deviations against this value-only z.

Conversely, fix a lottery P over value-based team plans. At each of the 6,292 value-based Banker decisions, sum over **all** plans and hidden states reaching it before minimizing. The sum of these minima and the fixed terms is the team's worst payoff against Banker strategies indexed by point values and public signals. By the preceding section, the bound covers arbitrary Banker deviations against this value-only P. For any such P and z,

    min_w U(P,w)  ≤  U(P,z)  ≤  max_Q U(Q,z).

[team.py](source/team.py) searches with an integer simplex dictionary, adding a best joint plan whenever the current bound fails. [security.py](source/security.py) extracts the equal-stake strategies. [split.py](source/split.py) permits deletion of inactive constraints during search. Every omitted response is covered by the two full checks above, independently of the search path. The [second implementation](source/audit/security.py) matches the bounds exactly using the ordered ledger. At equal stakes the two ends coincide, and Banker's fraction of the combined stakes is

    30095258666559434322386857118918673291171945053007264806009
    / 3526025055198863551995165166497891063002541583002418331880000.

### Independent coins and uniqueness

Only x = 10011 maximizes the team payoff against this z. The next best x is worse by 0.1049600282 basis points after optimizing Player 2. Every optimal team therefore uses the same deterministic x, so independent private coins suffice.

| Player 1's private values on five | 05 | 14 | 23 | 69 | 78 |
|---|---:|---:|---:|---:|---:|
| Nash draw probability | 1 | 180255/395392 | 0 | 1 | 1 |
| Team security draw probability | 1 | 0 | 0 | 1 | 1 |

All Player 2 and Banker actions are strict except seven ties on each side. The seven mixed Banker decisions must stay indifferent against any optimal team. Their seven linear equations in the tied Player 2 probabilities have a nonzero determinant. The transpose equations fix Banker's seven probabilities, because the displayed Player 2 strategy mixes at all seven ties. [unique.py](source/unique.py) and the audit derive the determinant independently.

The decision probabilities are therefore unique when indexed by point values and public signals, allowing arbitrary correlations among choices never made together. Each Player would have a selfish incentive to deviate from the team solution, so the team and individual questions have different answers.

## Limits

Other rules, changing shoes, choosing stakes, fees and repeated play are outside the result. Uniqueness concerns only the specified value tables.

## A Nash equilibrium and unequal stakes

### A three-way Nash equilibrium

At the exhibited equilibrium, Player 1 loses 0.88760652% of their own stake in expectation and Player 2 loses 0.85325842%. The maximum improvement from changing any of the three complete strategies unilaterally is **exactly zero**. There is no proof that this is the only three-way equilibrium of the physical game.

[ledger.py](source/ledger.py) represents each branch as a bilinear form in (1,x) and (1,y[s]). For a fixed Banker decision, the weighted change in Player net on drawing has the same form. At equal stakes 5,945 decisions have a strictly fixed sign over the whole cube. To certify a sign, first use coefficient bounds. If needed, fix each of the 32 pure x tables and minimize and maximize the remaining affine function over the five y bits. This leaves 347 uncertain decisions during discovery.

[hunt.py](source/hunt.py) searches numerically for a small set of mixed decisions, and [nash.py](source/nash.py) recovers probabilities by exact indifference. A Banker tie with Player 2 natural fixes x on 14. Four signal branches each have one Player 2 mix and one corresponding Banker mix, and their two indifferences determine each pair. Player 1's indifference fixes the remaining Banker probability. The search need not enumerate every possible support.

The independent [Nash verifier](source/audit/nash.py) reads the ordered counts and the [profile](source/nash.json) without these reductions. For actor A, hold the other two policies fixed, including their strategies after a change in an observed action. Strip A's own probability from each relevant row. Add all hidden states, other actions and chance outcomes consistent with each of A's information sets h, separately for draw and stand, giving D(h) and S(h). Include forced payoffs separately. With q(h) the proposed draw probability, the total attainable improvement in common units is

    sum_h [max(D(h), S(h)) − q(h) D(h) − (1−q(h)) S(h)].

No strategy can exceed this expression, and choosing a maximizing action at every h attains it. All three sums are exactly zero. There are 1, 4 and 5 indifferent decisions respectively, all mixed. The [mutation check](source/audit/nash.log) changes a strict action for each actor and recovers the predicted positive improvement. This proves existence of the displayed equilibrium.

### Unequal stakes can require a shared plan

The team game was solved again at nine stake splits, allowing secret coordination before play. The last column is a **necessity** result. It asks whether independent private randomization fails to attain the exact same team guarantee.

| Player 1 share | Banker security, % of combined | Number of Player 1 tables in support | Shared plan required |
|---:|---:|---:|:---|
| 10% | 1.12631258131 | 1 | No |
| 20% | 1.00782070072 | 2 | Yes |
| 30% | 0.93170912192 | 1 | No |
| 40% | 0.87569852598 | 3 | Yes |
| 50% | 0.85351800385 | 1 | No |
| 60% | 0.87270465319 | 2 | Yes |
| 70% | 0.92863201216 | 2 | Yes |
| 80% | 1.00589188183 | 2 | Yes |
| 90% | 1.12728208428 | 2 | Yes |

The [nine certificates](source/deciles.json) use Player 1 weights a = 1,…,9 and b = 10−a. Each record stores Banker's exact fraction, pure draw bits in increasing index 44(12s+t)+j from the low end, fractional overrides and a list of (probability, x, conditional y) triples. The [independent checker](source/audit/deciles.py) works directly from the ordered rows and verifies both bounds for all nine games, including the full set of Banker decisions.

Against a certified optimal Banker, only maximizing x tables can carry mass in any optimal team. For each such x, every strict Player 2 response is forced. The unknowns are the plan masses p[x] and the joint masses p[x] y[x,s,k] at tied decisions. A Player 1 natural uses no x decision, so all columns for the same natural-branch tie coincide. Retain their sum. No inference about how the sum splits between plans is needed.

Include normalization and require indifference at each Banker decision mixed in the certificate. These equalities are necessary for every optimal team, since either side can be paired with any optimum of the other. The resulting square integer systems have full ranks 13, 9, 7, 9, 8, 9, 7, 7, 5 in order. All plan masses and all nonnatural conditional draw probabilities are thus forced. For 10%, 30% and 50% only one x has positive mass. In the other six cases, a Player 2 decision depends on which x was selected.

| Player 1 share | Player 1 hands on which positive tables vary | Observed third card | Player 2 hand |
|---:|:---|---:|:---|
| 20% | 05 | 4 | 23 |
| 40% | 14, 23 | 0 | 05 |
| 60% | 14 | 2 | 05 |
| 70% | 14 | 2 | 69 |
| 80% | 14 | 3 | 05 |
| 90% | 14 | 6 | 05 |

At 60%, the tables 10011 and 11011 have masses approximately 0.69352643 and 0.30647357. After a visible 2 with private 05, Player 2 must stand under the first and draw under the second. Merely seeing the 2 cannot supply that information.

Card labels and order cannot supply it either. In the point-value construction above, give the two Players independent private coins. The random hypothetical x table is determined almost surely by its entries on the varying hands, since the other entries are constant. Those entries depend only on Player 1's private coins, Player 1's own order coin and the injections for values in the second column. For each witness, the union of the visible third-card value and the values in Player 2's pair is disjoint from all values in Player 1's varying hands. The second actor's hypothetical response to those fixed observations is therefore independent of x. Conditioning here is on the preselected table, before chance reaches the decision, and the game already accounts for the effect of x on the chance of seeing the signal. Independence contradicts the forced conditional difference.

The independent team space is a compact product of the two individual mixed-strategy simplexes, and the worst-case payoff is continuous. Failing to attain the bound therefore implies a strict loss of security for independent Players. Its magnitude is left open.

### The pattern persists near each tested share

Consider the difference between the best team guarantee with shared randomness and the best with independent decisions. Both guarantees are continuous in the stake share, because every fixed-strategy expectation changes by at most twice the absolute change in share, uniformly over strategies, and maxima and minima preserve this bound. A strict gap thus stays positive on a neighborhood of each of the six strict examples.

At each of 10%, 30% and 50%, the maximizing x is unique, and all tied Player 2 probabilities are strictly interior, as checked in [audit/deciles.py](source/audit/deciles.py). The normalization row fixes the only plan mass at one. Deleting it and its column from the nonsingular matrix leaves a nonsingular square matrix A of the coefficients of Player 2 probabilities in Banker's indifference equations. Its transpose gives the coefficients of mixed Banker probabilities in Player 2's indifference equations on the team payoff. Both systems depend continuously on the share, so they remain invertible locally and their solutions remain strictly interior. Keep the same pure decisions and solve the two systems at the perturbed share. All strict action comparisons, and the strict advantage of this x over each of the 31 optimized alternatives, persist by continuity. The two matching response bounds still hold, with one x and independent randomization.

The need for secret coordination is therefore locally constant around all nine examples. It changes status at least once in each of the five disjoint open intervals between consecutive tenths from 0.1 through 0.6, so **it changes at least five times between 10% and 60%**. This is an existence result for at least five distinct boundaries. It supplies neither their positions nor an upper bound on their number.

## Evidence and replay

* The [independent enumeration](source/audit/README.md) is documented separately. The [Nash](source/audit/nash.log) and [security](source/audit/security.log) logs include the exact rational bounds. The [nine certificates](source/deciles.json) and the [stake solver log](source/splits.log) cover the team games.
* The [Nash strategy](source/nash.json) and [security strategy](source/safe.json) include every decision. The [policy lookup](source/policy.py) accepts private point values and public signals only. Check terminal rules before querying.
* From `source/` use Python 3.11+ with assertions enabled and a C11 compiler supporting signed 128-bit integers. No external packages, network, GPU or training data are needed.

```sh
python3 -BS replay.py
python3 -BS policy.py nash P1 14
python3 -BS policy.py safe P2 05 2
python3 -BS policy.py safe B 06 S N
```

The replay rebuilds both counters, reconstructs the equal-stakes solutions and verifies all nine stake certificates. Add `--refit` to regenerate all nine as well. To inspect a single split directly, build `cc -O2 -std=c11 counts.c -o counts` then run `python3 -BS split.py 6 4`. The search has finite safety limits and may stop on untested parameters. Acceptance requires exact bounds.
