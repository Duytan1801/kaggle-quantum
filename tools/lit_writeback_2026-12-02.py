#!/usr/bin/env python3
"""lit_writeback_2026-12-02.py -- append this wake's verdicts to work/LIT_CACHE.md §1.

Idempotent: a row whose arXiv/DOI id is already in the file is skipped.
"""
from __future__ import annotations

import pathlib

LEDGER = pathlib.Path('/home/bandoc/Downloads/opencode/work/LIT_CACHE.md')
NOTES = '`work/recon/lit_loader_constructions_2026-12-02.md`'

ROWS = [
    # ---- read this wake, with numbers -------------------------------------------------
    ("2609.04160", "Vanilla Exact Synthesis of CNOT Circuits is NP-hard", "READ",
     "**CLOSED — a bound on the H72 plan search, not a lever.** Proves vanilla exact CNOT "
     "synthesis (minimum-size CNOT circuit, fixed qubit count, **no ancillas**, all-to-all) is "
     "**NP-hard** and its bounded decision version **NP-complete**; hardness persists with "
     "several structural relaxations, and the same argument \"also covers **Toffoli-count "
     "minimization in classical reversible circuits**\" (minimising T-count/depth or "
     "CNOT/H-count of Clifford+T circuits is NP-hard under poly-time Turing reductions). "
     "⇒ H72's missing plan search has **no generic exact algorithm**: the −270 CCX can only "
     "come from a *structure-specific* construction (lower-rank bilinear / H48), not from a "
     "better solver. This is why the campaign must hand-build constructions.", NOTES),
    ("2407.01671", "Quantum state preparation via free binary decision diagram", "READ",
     "**CLOSED — measured, structurally impossible for our loader.** Gives a circuit "
     "`|x> -> e^{iθf(x)}|x>` for a Boolean f with a weighted FBDD of N nodes using **O(N) "
     "Toffoli gates and N−1 ancillary qubits** (and an O(n²)/O(n²) example). Our loader is a "
     "multi-output (35-bit) table write. Exact node counts on our shipped table "
     "(`work/tools/bdd_loader_bound.py`, `work/recon/bdd_loader_bound.json`): **MOBDD 2,443 "
     "nodes per loader (1,219 leaves + 1,224 internal)** and **≈9,700 single-output BDD nodes "
     "per loader**, against our **205–245 CCX**. The leaf count is *forced*: the table has "
     "**1,219 distinct 35-bit outputs**, so any decision-tree representation needs ≥1,219 "
     "leaves ⇒ **N−1 ≥ 1,218 ancillas vs the 128-qubit loader cap (our loaders sit exactly at "
     "QUBIT_CAP)** and **O(N) ≳ 2,443 Toffoli vs our ~220**. ⇒ the entire BDD/FBDD construction "
     "family is dead for the chemistry loader; only algebraic (bilinear/low-rank) structure can "
     "beat the shipped plan.", NOTES),
    ("2503.03227", "SSR: A Swapping-Sweeping-and-Rewriting Optimizer for Quantum Circuit Transformation", "READ",
     "**OFF-LANE — wrong metric, wrong scale.** Extracts CNOT subcircuits and rewrites them to "
     "**depth**-optimal form with an off-the-shelf SAT solver (benchmarked on 6–16-qubit "
     "circuits). Our score is **Toffoli-count × width** (depth is free), our legs are 36 / 900 "
     "/ 128 qubits, and CNOT *count* is not what it minimises. No mechanism for our three legs.",
     NOTES),
    ("2606.15113", "Optimal Toffoli-Depth Multi-Controlled Toffoli Decomposition in 2D Qubit Layout", "READ",
     "**OFF-LANE — depth/connectivity metric.** Optimal **Toffoli-depth** MCT decompositions on "
     "2D grids/triangular/H-tree layouts with mapping-depth bounds. Our score counts Toffolis and "
     "ignores depth, locality and routing; the logical MCT keeps `n+1` working + `n−2` ancilla = "
     "2n−1 qubits in any case, and our opcodes top out at 3-qubit gates.", NOTES),
    ("2611.33938", "Algebraic Diversity of Switching Functions", "READ",
     "**OFF-LANE — classical logic synthesis.** NPN-class equivalence, spectra/cofactor "
     "**distance** lower bounds for 4–6-input switching functions, exact search over "
     "negations/permutations. No gate-count bound for reversible circuits. Corroborates "
     "2609.04160 (the best variable order is NP-hard).", NOTES),
    ("2603.28259", "PyEncode: An Open-Source Library for Structured Quantum State Preparation", "READ",
     "**OFF-LANE — wrong primitive.** SUM / PARTITION / TENSOR constructors for **amplitude "
     "encoding** of state vectors; cites Shende et al.'s **Ω(2^m)** gate lower bound for "
     "amplitude encoding. Our chemistry leg is a **classical table write** (QROM-style) and our "
     "invsqrt is a **phase oracle on a basis state** — neither prepares an amplitude vector.",
     NOTES),
    # ---- Crossref spillover triaged this wake ------------------------------------------
    ("doi:10.3390/electronics15112334", "Qrisp-Based Implementation and Experimental Evaluation of a T-Count-Optimized Non-Restoring Quantum Square-Root Circuit", "READ",
     "**CLOSED — wrong function and wrong cost axis.** A T-count-optimised **non-restoring √x** "
     "circuit with **2n+1 qubits and no garbage output** (≈43.44 % average T-count saving "
     "against Bennett-cleaned baselines; also 85–95 % qubit savings on cited baselines). We need "
     "**1/√x as a phase oracle** on 22 input bits, not √x as a value, and the verifier charges "
     "**Toffoli-equivalents × width**, not Clifford+T T-count (our opcodes top out at 3-qubit "
     "gates). The textbook 2n+1 shape is 45 qubits — worse than our 36 — and the published "
     "baseline family starts from a ≥54-qubit lookup-table construction.", NOTES),
    ("doi:10.22331/q-2026-07-22-2168", "Quantum state preparation with optimal T-count", "ABS",
     "**CLOSED — generic optimality bound, wrong object.** An optimal-T-count construction for "
     "**arbitrary** state vectors; our loader is a **structured** 11-bit-address → 35-bit-word "
     "table whose plan search is the H72 object. A generic bound does not constrain that search, "
     "and the per-state optimum it gives is irrelevant to a fixed table.", NOTES),
    ("doi:10.22331/q-2026-09-10-2208", "Sparse quantum state preparation with improved Toffoli cost", "ABS",
     "**CLOSED — sparse regime only.** Its Toffoli gain is for **sparse** state vectors (few "
     "non-zero amplitudes). Our loader writes a **dense** table (91,425 entries, 128 distinct "
     "values, 27.7 entries/CCX — measured) and the invsqrt is a phase oracle on a basis state. "
     "Same closure as 2607.28260.", NOTES),
    ("doi:10.3390/quantum8030097", "Ancilla-Shared Time Multiplexing of Three FCC Sheet Codes", "ABS",
     "**OFF-LANE — wrong domain.** Frequency-comb / quantum-LDPC **code-layout** ancilla "
     "multiplexing (one-third qubit saving at a 1.3× threshold cost). Our legs are reversible "
     "arithmetic circuits, not fault-tolerant code layouts; threshold physics does not enter the "
     "verifier cost model.", NOTES),
]

BULK = [
    ("2605.03123", "ffsim: faster simulation of fermionic quantum circuits", "Simulator throughput, no circuit-cost mechanism."),
    ("2611.32805", "Exploiting SU(2) Symmetry for Efficient Quantum State Preparation of Matrix Product States", "MPS symmetry reduction for amplitude preparation; we write a table / apply a phase oracle, and our opcodes cannot encode an MPS state."),
    ("2611.23528", "Singlet flags: using native entanglement to restore the circuit distance of shuttled qLDPC", "qLDPC hardware shuttling and circuit distance; unrelated to our three legs."),
    ("2611.22899", "A Dichotomy for Exact Quantum Circuit Amplitudes", "Complexity of computing exact amplitudes; we need a phase oracle and a table write, not amplitude evaluation."),
    ("2611.16271", "Hierarchical Decoding for Quantum Error Correction", "QEC decoder for error-correction codes; our DQI leg is a number-theory decoder with a different cost model."),
    ("2611.17158", "Efficient computation of PEPS gradients for optimized quantum state preparation", "PEPS gradient contraction; off-lane."),
    ("2611.13862", "Where to Approximate in Neurosymbolic Inference?", "Neurosymbolic inference; off-lane."),
    ("2611.13371", "Syndrome extraction for quantum LDPC codes in silicon", "Silicon QEC hardware; off-lane."),
    ("2601.03185", "FTCircuitBench: A Benchmark Suite for Fault-Tolerant Quantum Compilation and Architecture", "A benchmark suite, not a mechanism; no gate/ancilla bound we can use."),
    ("2610.41398", "Distilling Knowledge from Search: Decoder Model Factory for Quantum LDPC Codes", "ML decoder distillation for QEC codes; not our circuit cost function."),
    ("2610.40052", "Identifying Logical Operations from Syndrome Histories for qLDPC Codes", "QEC logical-operation identification; off-lane."),
    ("2611.18676", "Application-Oriented Evaluation of CPU/GPU Quantum Simulators", "Simulator benchmarks; off-lane."),
    ("2610.40886", "Clifford synthesis is NP-complete", "Hardness result for Clifford/phase-polynomial synthesis (depth, phase), not for a table loader's Toffoli count; no lever."),
    ("2610.38283", "Maximally-Matched Mixture Decoding for Correlated Atom Loss in Quantum LDPC Codes", "QEC decoding; off-lane."),
    ("2610.30321", "Extreme competition between stripes and superconductivity in the hole-doped Hubbard model", "Condensed-matter physics; off-lane."),
    ("2610.27260", "Optimal four-copy detection of the three-tangle and its fault-tolerant cost", "Entanglement-measure detection with fault-tolerant copies; off-lane."),
    ("2610.13880", "Bicycle Race: small two-block codes on the Pareto frontier", "qLDPC code families; off-lane."),
    ("2610.10731", "Single-shot magic state factories for quantum LDPC codes", "Magic-state factories; off-lane."),
    ("2610.09353", "Non-Orthogonal Amplitude Amplification for Hybrid CV-DV Quantum Processors", "Hybrid CV/DV amplitude amplification; off-lane."),
    ("2610.08667", "Fault-tolerant resource estimation for ground-state preparation via Lindblad simulation", "Resource *estimation*, not a construction; no circuit we could build."),
    ("2610.06574", "CT-bMPS: Approximate Tensor Network Contraction with Boundary MPS", "Tensor-network contraction; off-lane."),
    ("2610.04731", "Sum-of-squares compilation of matrix-model dynamics", "Hamiltonian-dynamics compilation; off-lane."),
    ("2609.01762", "Synthesis of Compact and Expressive Quantum-Circuit Optimizations", "A generic rewrite-pass synthesis/framework; no count or width bound for our structured circuits."),
    ("2609.39522", "Layer codes as quantum memories: syndrome extraction, thresholds and idle robustness", "QEC layer codes; off-lane."),
    ("2609.40351", "All Unitaries Have Constant Depth Quantum Circuits", "Depth result; depth is free in our score (Toffoli-count × width only)."),
    ("2609.28657", "Quantum computational advantage in random-circuit sampling on IBM superconducting quantum computers", "Advantage experiments on IBM hardware; off-lane."),
    ("2609.25947", "Bridge of Ψ's: Quantum Circuit Optimization with Schrödinger Bridges", "Continuous-time optimisation heuristic; gives no count/width bound for our structure."),
    ("2609.20464", "Neutral atom quantum computing for materials science and quantum chemistry", "Hardware/chemistry review; off-lane."),
    ("2609.09304", "Multivariate quantum state preparation with optimized tensor networks", "Amplitude preparation of MPS states; wrong primitive (we need a phase oracle / table write)."),
    ("2509.07855", "Improving fermionic variational quantum eigensolvers with Majorana swap networks", "Fermionic encoding + swap networks for VQE; off-lane."),
    ("2609.08908", "A Platform-aware Compilation Framework for Fault-tolerant Quantum Computation", "Platform-aware mapping/routing; our score ignores connectivity, depth and the target hardware."),
    ("2609.02361", "DMRG using Belief Propagation", "Tensor-network DMRG; off-lane."),
    ("2609.00852", "Structure-Aware Placement and Routing of Multi-Controlled Toffoli on Bivariate Bicycle Codes", "Placement/routing of MCX on qLDPC hardware; our opcodes are 3-qubit gates and we have no connectivity constraint."),
    ("2604.26663", "Hardware-Efficient Hamiltonian Simulation via Trotter-Initialized Variational Optimization", "Hamiltonian-simulation ansatz; off-lane."),
    ("2609.00169", "Exact learning of quantum noise with tensor networks", "Noise learning; off-lane."),
    ("2608.27901", "High-Throughput Normalized Min-Sum Belief Propagation Decoding", "QEC decoding; off-lane."),
    ("2608.19370", "Rethinking Quantum Circuits", "Perspective piece; no mechanism or bound."),
    ("2608.17023", "Hardware-Aware Compilation and Execution of Bivariate Bicycle Codes on Neutral-Atom Systems", "qLDPC on neutral atoms; off-lane."),
    ("2608.13110", "Classical Simulation and Design Frontiers for IBM's Doped Clifford Sampling Experiment", "Clifford sampling experiment; off-lane."),
    ("2608.11579", "Efficient Compilation for Hamiltonian Simulation via Global Binary Symplectic Form Simplification", "Hamiltonian-simulation compilation; our chemistry leg is a DFTHC weight fit plus a table load, not Hamiltonian simulation."),
    ("openalex:W7201930845", "Accelerating Quantum Chemistry through Compressed Hamiltonian Representation", "Hamiltonian compression; off-lane."),
    ("2608.05819", "Learning to Rank Tensor Network Contraction Plans for GPU-Accelerated Quantum Circuit Simulation", "Contraction-plan learning; off-lane."),
    ("2607.07942", "A hardware-efficient variational ansatz with an exact diagonal metric", "Variational ansatz design; off-lane."),
    ("2606.24475", "Exact log-depth preparation of highly entangled matrix product states", "Log-depth amplitude preparation of MPS states; wrong primitive and wrong metric (depth is free)."),
    ("2606.20975", "Solving Einstein Field Equations on a Digital Quantum Computer", "Application paper; off-lane."),
    ("2404.18104", "The Power of Shallow-depth Toffoli and Qudit Quantum Circuits", "Qudits and shallow-depth Toffoli; our verifier's gate set is qubits and depth is free."),
    ("openalex:W7166787349", "Toffoli-porttien toteutuskustannusten vähentäminen approksimaatioilla (reducing Toffoli implementation cost with approximations)", "Approximate Toffoli synthesis; our verifier charges exact Toffoli counts and the phase tolerance already sits at its limit, so an approximate gate cannot be charged less."),
]


def main() -> int:
    text = LEDGER.read_text()
    marker = '\n## 2. Read queue'
    if marker not in text:
        raise SystemExit('ledger section 2 marker not found')
    head, tail = text.split(marker, 1)
    added = 0
    lines = []
    for rid, title, status, verdict, where in ROWS:
        if rid in head:
            print(f'skip (already in ledger): {rid}')
            continue
        lines.append(f'| {rid} | {title} | {status} | {verdict} | {where} |')
        added += 1
    for rid, title, reason in BULK:
        if rid in head:
            print(f'skip (already in ledger): {rid}')
            continue
        lines.append(f'| {rid} | {title} | ABS | **OFF-LANE — {reason}** | `{NOTES}` |')
        added += 1
    if not lines:
        print('nothing to add')
        return 0
    block = '\n' + '\n'.join(lines) + '\n'
    head = head.rstrip('\n') + '\n' + block
    LEDGER.write_text(head + marker + tail)
    print(f'appended {added} verdict row(s) to work/LIT_CACHE.md §1')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
