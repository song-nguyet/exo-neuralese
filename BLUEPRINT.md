# Exo-Neuralese: Future Alien/Space Technology Blueprint

## 1. Problem

Interplanetary and interstellar AI agents cannot rely on:
- continuous high-bandwidth links (light-minute to light-year delays),
- trusted infrastructure (relays may be Byzantine or physically degraded),
- Earth-centric time or coordinate frames,
- lossless hardware (radiation flips bits, links drop packets).

Neuralese — continuous latent vectors exchanged without text decoding — is a
candidate transport, but needs delay-tolerant, radiation-aware, formally checked
primitives.

## 2. Ten concrete directions

1. **Delay-tolerant latent bundle (DTN-latent):** store-and-forward bundle with
   erasure coding; local delivery deadlines; custody transfer.
2. **2-of-3 / k-of-n latent erasure coding:** Reed–Solomon / XOR-family codes
   over finite fields with verified decode guarantees.
3. **Radiation-aware keyed continuous frames:** parity/checksum + epoch tags,
   replay windows, single-bit-flip detection; formal finite-state model.
4. **Causal-cone routing:** only route to events inside future light cone;
   Lean proves causal precedence transitivity and latency monotonicity.
5. **Byzantine quorum federation:** 3f+1 replica quorums; 4-node maintenance
   quorum intersection; signed custody receipts.
6. **Age/entropy-aware latent compression:** MERA/SSPJ-like hierarchical
   compression with explicit fidelity budget; delay-tolerant memory bank.
7. **Epoch ratchet & one-time-pad involution:** forward-secret session epochs;
   formal XOR/OTP involution as a warm-up for verified AEAD composition.
8. **Post-quantum / alien-key agility:** algorithm identifier fields, downgrade
   protection, hybrid signatures; verified wire format constants.
9. **Radio-blackout recovery:** checkpointed latent state + partial replay;
   prove store-and-forward conservation and bounded duplicate count.
10. **Self-describing 64-byte Exo frame:** magic/version/flags/source/dest/
    epoch/payload/parity/tag; fixed layout simplifies formal parsers.

## 3. Threat model

- **Adversary:** Byzantine relay, bit-flipping radiation, replay, reflection,
  partition, unknown clock skew.
- **Assumptions to verify later:** cryptographic unforgeability (requires
  verified crypto / concrete security, not covered by this prototype), hardware
  fault model, physical link availability.
- **What Lean checks here:** finite algebraic/finite-state properties only.

## 4. Architecture

```text
Agent A latent h
  -> [encoder] 2-of-3 (a,b,a+b) + parity + epoch tag
  -> [causal router] only forward if event lies in future light cone
  -> [store-and-forward queue] custody transfer, retry
  -> [quorum replicas 4] any 2 quorums of size >=3 intersect
  -> [decoder] recover from any 2-of-3 symbols; reject parity mismatch
  -> Agent B latent h
```

## 5. Lean-verified core (this repo)

- `enc3`, `recover_01/02/12`: any two of three symbols recover `(a,b)` over `ℚ`.
- `encXor`, `encXor_recover_01/02/12`: a carry-free bitwise XOR 2-of-3
  erasure code over arbitrary natural symbols (recover from any two of
  `(a, b, a xor b)`).
- `parity_detects_single_flip`: exhaustive 4-bit parity flip detection.
- `otp_involution`: `(m xor k) xor k = m` for 4-bit symbols;
  `otp_involution_general`: the same identity for all natural numbers.
- `quorum_intersection_4`: any two quorums of ≥3 of 4 nodes intersect;
  `quorum_intersection_7`: any two 5-of-7 quorums (f=2) intersect;
  `quorum_intersection_general`: any two subsets of `{0,...,n-1}` with more
  than `n/2` members intersect for arbitrary `n`, proved via a Bool counting
  argument (union/intersection sum identity + pigeonhole).
- `parity8_detects_single_flip`: exhaustive 8-bit parity detection;
  `parityW_flip_bit`: flipping any bit below width `w` toggles Bool parity
  (`parityW`) for arbitrary `w`, proved via bit tests and induction.
- `parityW_fold_flip`, `parityW_odd_flips_detected`,
  `parityW_even_flips_restore`: radiation burst model — any odd number of
  in-range bit flips toggles parity, any even number restores it.
- `majority_agrees_with_any_pair`: exhaustive majority-of-3;
  `majority_agrees_general`: symbolic proof for all `0/1` natural bits.
- `ratchet`, `ratchet_ge`, `ratchet_idempotent`, `ratchet_rejects_old`,
  `ratchet_advances`: epoch replay guard is monotone, idempotent, rejects old
  epochs and advances to newer ones.
- `admitPacket`, `admitPacket_replay_rejected`, `admitPacket_new_marks_seen`,
  `admitPacket_new_then_reject`, `admitPacket_preserves_seen`: packet-id
  seen-set replay protection — replay is rejected, a new id is marked seen,
  immediate replay is rejected, and previously seen ids are preserved.
- `causal_trans`: causal precedence in 1+1 spacetime is transitive;
  `causal_antisymm`: together with reflexivity it forms a partial order
  (two events causally precede each other only if identical).
- `latency_monotone`: nonnegative hop delay makes delivery monotone in hop count.
- `enqueue`, `enqueue_length`, `deliverOne`, `deliverOne_empty`,
  `deliverOne_preserves_head`, `deliverOne_conserves_total`,
  `deliverOne_delivered_length`: DTN store-and-forward queue — append grows the
  queue by one; custody transfer moves the head packet to delivered, preserves
  the head packet, conserves total packet count, and grows delivered by one.
- `ingestPacket`, `ingestPacket_epoch_ge`, `ingestPacket_advances_newer`,
  `ingestPacket_replay_keeps_seen`, `ingestPacket_new_marks_pair`: combined
  epoch ratchet and `(epoch, packetId)` replay guard — accepted epochs never
  decrease, newer epochs advance, replayed pairs leave the seen set unchanged,
  and new pairs are recorded.
- `exo_frame_size`: 64-byte frame field sum; `fieldOffset`, `fieldSize`,
  `frame_field_offsets_contiguous`, `frame_field_offsets_end`: all nine fields
  tile bytes `0..63` contiguously with no gaps or overlaps.

All use kernel reduction/proofs only: no `sorry`, no custom axiom, no native
evaluation; allowed axioms are `propext`, `Classical.choice`, `Quot.sound`.

## 6. Roadmap

- **Phase 0 (done):** kernel-only algebraic core + Python reference tests.
- **Phase 1:** general k-of-n Reed–Solomon over finite fields; proof of decode
  from any k symbols; wire-format parser proofs.
- **Phase 2:** verified cryptographic composition (X25519/AEAD/HMAC) using
  existing verified libraries or extracted code; epoch/replay state machine.
- **Phase 3:** distributed consensus model (quorum/timeout/Byzantine) with
  safety/liveness assumptions; causal routing on real light-cone graphs.
- **Phase 4:** Rust/Zig embedded implementation with no_std, radiation tests,
  hardware-in-the-loop; refinement proof or differential test harness.
- **Phase 5:** ground/space analogue field trial: lunar/LEO relay testbed,
  delay-tolerant agent collaboration benchmarks.

## 7. Honest limits

Lean proves properties of reduced formal definitions, not equivalence to a
future Rust/C implementation or physical radiation survival. Cryptographic
security requires concrete assumptions and independent review.
