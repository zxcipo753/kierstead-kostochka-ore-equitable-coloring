# Proof of the Kierstead–Kostochka Ore-Type Equitable Coloring Conjecture

**Peiwei Wu and Qian Peng** · Version 2.1.0 · December 14, 2026  
[Release v2.1.0](https://github.com/zxcipo753/kierstead-kostochka-ore-equitable-coloring/releases/tag/v2.1.0) · [Zenodo concept DOI 10.5281/zenodo.25112948](https://doi.org/10.5281/zenodo.25112948) · [Read the preprint](main.pdf) · [LaTeX source](main.tex) · [Lean 4 formalization](lean/) · [Supplementary Python program](verify_kk_ore_equitable.py)

> **Lean 4.35.0 + Mathlib Full-Paper Formalization Verified (`lake --wfail build`, `leanchecker`, `leanchecker-paranoid`, Rust `nanoda_bin` — 4/4 PASS):** 100% zero-hypothesis end-to-end formalization of **all 13 exported theorems** of the paper under [`lean/`](lean/) (`42` files, `48,780` lines, `0 sorry`, `0 admit`, `0` custom axioms, `0 native_decide`, `0 unsafe`, `0` warnings; `27/27` audited targets = `13` theorems + `13` native Mathlib `rfl` Spec-Gates + `KKOre.Audit.verified_bundle`; standard axioms `[propext, Classical.choice, Quot.sound]` only; replayed over `19,427` exported declarations / `13,303` theorems by `leanchecker`, `leanchecker-paranoid`, and independent Rust kernel `nanoda_bin` with `0` errors).

## Lean 4 Formalization (100% Full-Paper Zero-Hypothesis Quadruple-Kernel Verified)

All 13 exported theorems of the preprint — the main Ore-type equitable coloring theorem, the Chen–Lih–Wu and Kierstead–Kostochka Theorem 1 corollaries, the disconnected-graph exact criterion and $K_r$-factor characterization for $r \ge 6$, prescribed monochromatic edges, set-aside Hall-capacity allocation, the degree-sequence clique criterion, the CLSW sufficient conditions and full $r = 3$ closure, and the one-vertex exact obstruction with both tightness witnesses — are formally machine-checked end to end with zero extra hypotheses in **Lean 4 (`leanprover/lean4:v4.35.0`)** across **42 Lean files (48,780 lines)** with **`0 sorry`**, **`0 admit`**, **`0 custom axioms`**, **`0 native_decide`**, **`0 unsafe`**, and **`0` compiler warnings**. Every exported declaration depends solely on the three standard Lean axioms (`propext`, `Classical.choice`, `Quot.sound`) and passes independent quadruple-kernel verification across all **19,427 exported declarations (13,303 theorems)**:

| Checker | Scope | Result | Time |
| --- | --- | --- | --- |
| `lake --wfail build KKOre` (`lean4:v4.35.0`) | All 42 Lean files (48,780 lines) | PASS (0 warnings) | 2.06 s (cached) |
| `leanchecker --from-export` | All 19,427 exported declarations | PASS (0 errors) | 79.95 s |
| `leanchecker-paranoid --from-export` | All 19,427 exported declarations | PASS (0 errors) | 110.41 s |
| Rust `nanoda_bin` (4 threads) | All 19,427 exported declarations (13,303 theorems) | PASS (0 errors) | 21.24 s |

### Verified Full-Paper Declarations (13 Theorems + 13 `rfl` Spec-Gates + Bundle = 27/27 Targets)

| Declaration | Paper Result | Proof Module / Export | `rfl` Spec-Gate |
| --- | --- | --- | --- |
| `KKOre.kierstead_kostochka_ore` | Main Theorem (Kierstead–Kostochka Conjecture 3, $r \ge 3$) | [Main.lean](lean/KKOre/Main.lean) | `spec_gate_kierstead_kostochka_ore` |
| `KKOre.chen_lih_wu` | Corollary (Chen–Lih–Wu Conjecture, $r \ge 3$) | [Corollaries.lean](lean/KKOre/Corollaries.lean) · [Main.lean](lean/KKOre/Main.lean) | `spec_gate_chen_lih_wu` |
| `KKOre.kierstead_kostochka_2008_thm1` | Corollary (Kierstead–Kostochka Theorem 1, $r \ge 2$) | [Corollaries.lean](lean/KKOre/Corollaries.lean) · [Main.lean](lean/KKOre/Main.lean) | `spec_gate_kierstead_kostochka_2008_thm1` |
| `KKOre.disconnected_exact_criterion` | Corollary (Disconnected graphs exact failure criterion, $r \ge 3$) | [Exact.lean](lean/KKOre/Exact.lean) · [Main.lean](lean/KKOre/Main.lean) | `spec_gate_disconnected_exact_criterion` |
| `KKOre.equal_coloring_iff_kr_factor_ge_6` | Corollary (Equal colorings iff $K_r$-factor for $r \ge 6$) | [Exact.lean](lean/KKOre/Exact.lean) · [Main.lean](lean/KKOre/Main.lean) | `spec_gate_equal_coloring_iff_kr_factor_ge_6` |
| `KKOre.prescribed_monochromatic_edges` | Prescribed monochromatic edges & minimum $\max\{1, c\}$ | [Prescribe.lean](lean/KKOre/Prescribe.lean) · [Main.lean](lean/KKOre/Main.lean) | `spec_gate_prescribed_monochromatic_edges` |
| `KKOre.set_aside_hall_allocation` | Proposition 14.1 (Set-aside Hall-capacity allocation) | [Allocation.lean](lean/KKOre/Allocation.lean) · [Main.lean](lean/KKOre/Main.lean) | `spec_gate_set_aside_hall_allocation` |
| `KKOre.degree_sequence_clique_criterion` | Corollary 14.2 (Degree-sequence clique criterion) | [Sequence.lean](lean/KKOre/Sequence.lean) · [Main.lean](lean/KKOre/Main.lean) | `spec_gate_degree_sequence_clique_criterion` |
| `KKOre.clsw_conjecture_sufficient` | Proposition 14.3 (CLSW degree-sequence sufficient conditions) | [CLSW.lean](lean/KKOre/CLSW.lean) · [Main.lean](lean/KKOre/Main.lean) | `spec_gate_clsw_conjecture_sufficient` |
| `KKOre.clsw_conjecture_r3` | Proposition 14.3 (Full CLSW conjecture for $r = 3$, all orders) | [CLSW.lean](lean/KKOre/CLSW.lean) · [Main.lean](lean/KKOre/Main.lean) | `spec_gate_clsw_conjecture_r3` |
| `KKOre.one_vertex_exact_obstruction` | Corollary 14.4 (Exact one-vertex obstruction characterization) | [Cone.lean](lean/KKOre/Cone.lean) · [Main.lean](lean/KKOre/Main.lean) | `spec_gate_one_vertex_exact_obstruction` |
| `KKOre.one_vertex_tightness_k1_2r_sub_1` | Corollary 14.4 tightness witness ($K_{1,2r-1}$) | [Parity.lean](lean/KKOre/Parity.lean) · [Main.lean](lean/KKOre/Main.lean) | `spec_gate_one_vertex_tightness_k1_2r_sub_1` |
| `KKOre.one_vertex_tightness_k3_2r_sub_3` | Corollary 14.4 tightness witness ($K_{3,2r-3}$) | [Parity.lean](lean/KKOre/Parity.lean) · [Main.lean](lean/KKOre/Main.lean) | `spec_gate_one_vertex_tightness_k3_2r_sub_3` |

All 13 `KKOre.Audit.spec_gate_*` definitional `rfl` gates and the combined conjunction `KKOre.Audit.verified_bundle` live in [Audit.lean](lean/KKOre/Audit.lean), and all 27 audited targets depend solely on `propext`, `Classical.choice`, and `Quot.sound`.

Audit artifacts tracked in `lean/`: [lean_audit_report.json](lean/lean_audit_report.json), [nanoda_report.txt](lean/nanoda_report.txt), [axioms_report.txt](lean/axioms_report.txt), and [check_lean.py](lean/check_lean.py). The complete standalone kernel-replay archive `kkore_v201_export.ndjson.gz` (39.1 MB, SHA-256 `a32829d60a7ce425c79e59edca171d49bfa542788c379e36533aa6a7953fa230`; uncompressed NDJSON SHA-256 `f4ed1653a4dfb64dd6b7e2b9f15502c1cdf881d536876122b44a2f6747dd34fe`) is attached to the [GitHub Release v2.1.0](https://github.com/zxcipo753/kierstead-kostochka-ore-equitable-coloring/releases/tag/v2.1.0).

### Reproducing the Lean 4 Build and Quadruple-Kernel Audit

```sh
cd lean
lake --wfail build KKOre
python3 check_lean.py \
  --json-out lean_audit_report.json \
  --nanoda-out nanoda_report.txt \
  --axioms-out axioms_report.txt \
  --archive kkore_v201_export.ndjson.gz
```

To replay the published standalone export `kkore_v201_export.ndjson.gz` directly without rebuilding Mathlib:

```sh
gunzip -k kkore_v201_export.ndjson.gz
leanchecker --from-export kkore_v201_export.ndjson
leanchecker-paranoid --from-export kkore_v201_export.ndjson
```

## The result

Let $r\ge 3$ and let $G$ be a finite simple graph of order $n\ge 1$. Suppose $d_G(u)+d_G(v)\le 2r$ for every edge $uv$. If $G$ has no proper $r$-coloring with class sizes differing by at most one, then it has a component $K_{r+1}$ or $K_{m,2r-m}$ for some odd $1\le m\le 2r-1$.

This is [Kierstead and Kostochka's Conjecture 3](https://doi.org/10.1016/j.jctb.2007.07.003). For a connected graph these are exactly the exceptions. In a disjoint union, two odd bicliques can balance one another, and a single isolated vertex suffices beside one odd biclique. Under $\Delta(G)\le r$ both shores must have size $r$. This yields the Chen–Lih–Wu conjecture, also treated in the [companion preprint on maximum degree](https://doi.org/10.5281/zenodo.25111902).

## Reading the proof

At order $rs$ a near coloring has one class of size $s-1$, one of size $s+1$, and all others of size $s$. A class is accessible if a directed path of single-vertex moves leads to the short class. Maximize the number $a$ of accessible classes and put $b=r-a$.

| Sections | Argument |
| --- | --- |
| 1–2 | Padding reduces all orders to multiples of $r$. Moving a single uncolored vertex produces the near coloring. |
| 3–5 | When $b=1$, balanced path switches and a matching force a common triple in Lemma 5.1 and then a component $K_{3,2r-3}$. |
| 6–7 | After exceptional bicliques are removed, a count using restored cliques gives the surplus of two in (7) and excludes $a=1$. |
| 8–10 | Lemma 8.1 counts departing payers. Figure 1 shows how a final insertion can meet a damaged component. Figure 2 distinguishes the two triangle operations. Lemma 10.1 recovers each history from its last ordered edge and bounds its multiplicity. |
| 11–12 | Table 1 lists the helper choices and fixed data for (12). The paths to the vacancy limit the loss of runs. When $a=2$ one surviving exit suffices. |
| 13 | With the reserve fixed, the comparison proves (18). Allowing the reserve to move in the final count forces $2b+1$ common neighbors of its $2a-1$ vertices. |

## Reproduction (PDF and Python checks)

The bibliography and the two vector figures are in the LaTeX file. Build with Tectonic from the directory containing it.

```sh
tectonic --keep-logs main.tex
```

The supplementary Python program uses Python 3.9 or later and the standard library. It runs in a single process, takes no input files and reads its own source for the syntax audit.

```sh
set -eu
export OMP_NUM_THREADS=1
out=$(mktemp -d)
python3 -W error -I -B verify_kk_ore_equitable.py > "$out/normal"
python3 -W error -I -B -O verify_kk_ore_equitable.py > "$out/optimized"
cmp "$out/normal" "$out/optimized"
cat "$out/normal"
python3 -I -B -c 'import hashlib, sys; print(hashlib.sha256(sys.stdin.buffer.read()).hexdigest())' < "$out/normal"
```

On CPython 3.9.7 the two runs gave identical output, beginning with `AST 0/0/0/0` and ending with `semantic negatives rejected 28` and `PASS`. The four counts cover dynamic execution or import calls, assertions, `pass` statements and bare exception handlers. The syntax audit also rejects true division, floating or complex literals and imports outside the standard-library allowlist.

The SHA-256 digest of the common output is `90bd2783037483f231bfb78db05fd23aaf5df8028773ab07f4f4bddee1fbb5d8`.

| Check | Coverage |
| --- | --- |
| Algebra | Four integer polynomial identities, comprising the two cases of (13) and the two lost-run formulas. Exact rational comparisons cover 54,694 cost profiles and 3,772 deficit profiles. |
| Six vertices | Of all 32,768 labeled graphs, 13,349 satisfy the three-color degree bound. Complement matching and an independent coloring search agree on all of them, including 46 failures of equitable colorability. |
| Bicliques | 896 ordered splits for $3\le r\le30$, including 924 vertex-deletion repairs of odd splits. The checker requires exactly $r$ classes and checks every surviving vertex identity. Another 168 examples pair distinct odd splits. |
| Matchings and lifts | 739,320 deficient set systems and 125,283 common clique lifts. |
| Exchanges | 1,662 generated chains of disjoint pieces decoded from their last ordered edges and original contacts. Two further histories have different departures with a common recipient. Both orientations of the triangle argument are tested at 12 odd cycle lengths. |
| Prescribed deletions | 11,464 complete orders on even paths through order 12. In 22,928 comparisons a single pendant pair is replaced beside the path, with or without an extra attachment. Each comparison checks deletion of the replacement and the remaining edges. |
| Two substitutions | 100 local histories and 131,328 interleavings with path or even-cycle deletions through order eight, including 120,032 uses of shortened edges. The entire residual graph is compared after each step. |
| Access and reserves | Independent forward searches verify the exact reachability masks for 66,066 exit patterns on one to four names, including 19,161 failures. Separate tests cover finite reserve allocations and 78 colorable examples attaining the local bound. |

The 28 negative controls include the first forbidden degree sum $2r+1$, a deficit of exactly $-1$, an undeleted pair, a false reachable name and a partition into too many colors. The program also checks expected case counts in the main regression families.

These families overlap. The generated exchanges model local incidences. The manuscript proves separation for arbitrary histories, replay in the changing graph, preservation of exits, endpoint multiplicities and membership in the minimizing families.

## Authors and citation

- [Peiwei Wu](https://orcid.org/0009-0008-3096-1669)
- [Qian Peng](https://orcid.org/0009-0009-2486-2485), corresponding author · [qianpeng@student.unimelb.edu.au](mailto:qianpeng@student.unimelb.edu.au)

MSC 2020 · 05C15. Zenodo concept DOI: [10.5281/zenodo.25112948](https://doi.org/10.5281/zenodo.25112948). The [citation file](CITATION.cff) gives the preferred manuscript citation. The [deposit metadata](.zenodo.json) lists the related papers.

The manuscript, figures and documentation use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The Lean 4 formalization and Python verification program use the [MIT License](LICENSE).
