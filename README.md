# Six-deck baccara banque

At equal stakes with six decks, Banker can guarantee an expected net that rounds to 0.853518003855% of the combined stakes against two cooperating Players. A three-way Nash equilibrium is also verified.

Steven Hou · December 18, 2026 · [Game Theory Suite](https://stevehou.com/work/game-theory/2026-12-18) · [All repositories](https://github.com/Steve8323/game-theory-suite) · [Research process](https://github.com/Steve8323/game-theory-suite/blob/main/method.md)

### [What Banker can force against a team in baccara banque](banque/paper.md)

At equal stakes in six-deck baccara banque, Banker's exact security value against two cooperating Players rounds to 0.853518003855% of the combined stakes.

[Web paper](https://stevehou.com/work/game-theory/2026-12-18/banque) · [PDF](banque/paper.pdf) · [Source](banque/source/)

From the repository root, run the following in a POSIX shell.

```sh
(cd banque && cd source && python3 -BS replay.py)
```

## Status

These are AI-assisted research preprints with internal checks. Each paper identifies earlier work and states the scope of its contribution. Neither publication priority nor external peer review is claimed.

## Reproduction

Use Python 3.12 with assertions enabled. Some checks use a C11 or C++17 compiler with Clang or GCC extensions and Node.js 22 or later. Each paper gives its exact requirements. The commands given for each paper test the main certificates. Larger table rebuilds, optional solvers and independent comparisons are documented separately where applicable. Checks on sample inputs do not certify the infinite induction steps. Those require the proofs.

To check the files on macOS, run `shasum -a 256 -c SHA256SUMS` from this repository. On Linux use `sha256sum -c SHA256SUMS`.

## Reuse

See [LICENSE](LICENSE) for the MIT software license and CC BY 4.0 terms for the text and original data. Please cite the specific paper and revision you used.
