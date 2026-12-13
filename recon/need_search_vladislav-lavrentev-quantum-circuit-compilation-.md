# Model-driven search: Vladislav Lavrentev quantum circuit compilation DQI decoder

run 2026-12-13 07:57:39 (UTC) — `harness/need_search.py`

## Source repos (github) — generator + evaluator leads

* [lfd/qce2026-dqi-tutorial](https://github.com/lfd/qce2026-dqi-tutorial) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  # Estimate DQI solution quality for degree ℓ = 3
dqi = Dqi(prob)
print("DQI:", dqi.estimate_solution_quality(l = 3))
 ... - l: Determines the degree of the DQI polynomial: larger = potentially better performance, too large = performance degrades due to decoding errors. If left empty, l defaults to d

* [lfd/dqi-kit](https://github.com/lfd/dqi-kit) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  - 6 implemented classical decoders + the ability to implement custom decoders ... The container runs examples.py, which applies DQI and simulated annealing to three small problems (knapsack, minimum vertex cover and maximum 3-colorable subgraph).  ... # Estimate the DQI solution quality for degree l

* [BCG-X-Official/dqi](https://github.com/BCG-X-Official/dqi) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  3. Develop a detailed **quantum circuit implementation** of the Decoded Quantum Interferometry (DQI) algorithm using a **quantum version of belief propagation**, a heuristic algorithm for decoding LDPC codes.

- Implements a **full quantum-circuit realization of DQI**, including a **quantum binary b

* [cotrum/BFWHT-DQI](https://github.com/cotrum/BFWHT-DQI) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  A compact, reproducible implementation of Decoded Quantum Interferometry (DQI) for max-XORSAT using MONARQ's (FCSI 2026) custom blocked fast Walsh-Hadamard transform  (FWHT) decoder, with a reversible exhaustive-search implementation as the reference.

The repository contains the complete seven-stag

* [BankNatchapol/DQI-Circuit](https://github.com/BankNatchapol/DQI-Circuit) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This repository provides an implementation of the Decoded Quantum Interferometry (DQI) algorithm originally introduced in arXiv:2408.08292. Detailed implementation choices, performance benchmarks, and extensions are described in our paper "Quantum Circuit Design for Decoded Quantum

* [corcondor/gvqcc](https://github.com/corcondor/gvqcc) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  大きい KMB 回路を全展開せずに調べる監査ツール、共有積を式に起こす解析器、有限体演算の検証コードをまとめています。2026-11-14には、実際の公開 821bf8d157c0 回路を改良し、公式DQI検証コードの102,400ショット検証まで実施しました。大きい回路ファイルは再現スクリプトで取得・生成します。 ... 追加の384件のCCX削減を組み合わせたv2が、ローカルとKaggle競技添付環境の両方で、公式DQI検証コードの102,400ショット検証にPASSしました。値エラー・位相エラーはともに0です。 従来の96件の削減と合わせて、構造変換による削減は480 CCXです。量子ビ

* [lavrentevda/Tyuiu.LavrentevDA.Sprint2](https://github.com/lavrentevda/Tyuiu.LavrentevDA.Sprint2) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  <tr><td colspan="3">Latest commit
Dmitryi Lavrentev
and
Dmitryi Lavrentev
Task1
2 years ago
270f112 · 2 years ago
History
4 Commits
Open commit details
4 Commits</td></tr>
<tr><td colspan="2">Tyuiu.LavrentevDA.Sprint2.Task0.V2.Lib</td><td>Tyuiu.LavrentevDA.Sprint2.Task0.V2.Lib</td><td>Add project fi

*dropped 1 stale/dead repo hit(s) (verified against the live GitHub API): `gvqcc/pulls` — do NOT enqueue these.*

