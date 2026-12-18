# Six-deck baccara banque

Exact three-player Nash and team certificates with card removal and observable first-player signals.

Steven Hou · December 18, 2026 · [Game Theory Suite](https://stevehou.com/work/game-theory/2026-12-18) · [All repositories](https://github.com/Steve8323/game-theory-suite) · [Research process](https://github.com/Steve8323/game-theory-suite/blob/main/method.md)

### [Equilibria and shared randomness in six-deck baccara banque](banque/paper.md)

In a six-deck game the need for a shared plan switches at least five times as the stake split changes. Exact response bounds separate team play from three-way equilibrium.

[Web paper](https://stevehou.com/work/game-theory/2026-12-18/banque) · [PDF](banque/paper.pdf) · [Source](banque/source/)

From the repository root, run the following in a POSIX shell.

```sh
(cd banque && cd source && python3 -BS replay.py)
```

These are AI-assisted research preprints with internal checks. The papers identify earlier work and state the scope of the contributions. Neither publication priority nor external peer review is claimed.

## Reproduction

Use Python 3.12 with assertions enabled. Some checks use a C11 or C++17 compiler with Clang or GCC extensions and Node.js 22 or later. Individual papers give the exact requirements. Commands above test the main certificates. Larger table rebuilds, optional solvers and independent comparisons are documented separately where applicable. Checks on sample inputs do not certify the infinite induction steps. Those require the proofs.

To check the files on macOS, run `shasum -a 256 -c SHA256SUMS` from this repository. On Linux use `sha256sum -c SHA256SUMS`.

## Reuse

See [LICENSE](LICENSE) for the MIT software license and CC BY 4.0 terms for the text and original data. Please cite the specific paper and revision you used.
