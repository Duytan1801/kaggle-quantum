# H24 targeted divider-wire probe — pre-registration (2026-11-22)

## Question

Can the 39 q generator lose one or two physical wires by borrowing **q38** or
**q37** during the reverse-carry window (the window currently rewritten by
`work/tools/h24_pipeline_carry.py`)?

The existing stride-25 affine census found only the q29 carry relation in that
window.  It may have missed short relations between sampled op indices.  This
probe scans the carry window at **every op**, on forced-zero, forced-one, and
multiple independent HMR outcome streams.

## Pre-registered outcomes

### CONFIRMED

A relation is admissible only if all of the following hold:

1. in the carry window, q37 or q38 is an exact GF(2) affine function of other
   wires over all 3,133,452 legal x inputs;
2. the same relation holds for forced-zero, forced-one, and at least five
   independent HMR outcome streams (so it is salt-invariant);
3. the source wires remain live throughout the proposed borrow interval;
4. an explicit op-level rewrite can restore the borrowed wire and share its
   physical storage without changing any other wire's value;
5. the complete-state and phase comparison passes on all seven streams.

Only then is a 38 q or 37 q build a submission candidate.

### KILLED

If the every-op scan finds no nontrivial q37/q38 affine relation in the carry
window on any tested stream, the **affine-borrow** sub-lane is killed.  A
second kill condition applies if relations exist but their source wires are
not live throughout the borrow interval: in that case the relation is not
physically lendable and this sub-lane is closed.

### Non-goals

This probe does not re-test the already killed generator-specific angle refit
or repeated-product retention leaves, and it does not treat a relation that
holds only for one random measurement stream as a borrow.
