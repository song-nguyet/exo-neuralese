# Exo-Neuralese — Delay-Tolerant Interplanetary Latent Bus

**Next big tech / future alien-space technology blueprint + Lean-verified core.**

Exo-Neuralese is a speculative protocol stack for moving compressed latent
thought (neuralese vectors) between agents separated by light-minutes, radiation,
intermittent links and untrusted relay nodes. This repo contributes:

1. **BLUEPRINT.md** — 10 concrete future-tech directions, threat model,
   architecture and staged roadmap.
2. **ExoNeuralese.lean** — kernel-only Lean 4 model: 2-of-3 erasure recovery
   (Rat additive and general Nat XOR codes),
   single-bit parity detection, one-time-pad involution, 4-node quorum
   intersection, causal-cone transitivity, latency monotonicity, 64-byte frame.
3. **exo_sim.py + tests/** — executable rational reference model.
4. **verify.sh** — Python tests + Lean build + grep gate + transitive axiom audit.

## Run

```sh
cd ~/projects/exo-neuralese
./verify.sh
```

Requires the source-built Lean 4.39 stage1 at
`~/projects/lean4/build/release/stage1/bin` (override with `LEAN_BIN=...`).

## Scope and honesty

This is a **formal-model + reference-simulation prototype**, not a flight
certified protocol. Lean proves exact finite/rational algebraic properties of
the models; it does not prove implementation equivalence or radiation/hardware
behaviour. Cryptographic and physical claims require separate verification.
