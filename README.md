# Proof of the Kierstead–Kostochka Ore-Type Equitable Coloring Conjecture

**Peiwei Wu and Qian Peng** · December 12, 2026  
[Read the preprint](main.pdf) · [LaTeX source](main.tex) · [Supplementary Python program](verify_kk_ore_equitable.py)

## The result

Let $r\ge 3$ and let $G$ be a finite simple graph of order $n\ge 1$. Suppose $d_G(u)+d_G(v)\le 2r$ for every edge $uv$. If $G$ has no proper $r$-coloring with class sizes differing by at most one, then it has a component $K_{r+1}$ or $K_{m,2r-m}$ for some odd $1\le m\le 2r-1$.

This is [Kierstead and Kostochka's Conjecture 3](https://doi.org/10.1016/j.jctb.2007.07.003). For a connected graph these are exactly the exceptions. In a disjoint union, two odd bicliques can balance one another, and a single isolated vertex suffices beside one odd biclique. Under $\Delta(G)\le r$ both shores must have size $r$. This yields the Chen–Lih–Wu conjecture, also treated in the [companion preprint on maximum degree](https://doi.org/10.5281/zenodo.25111902).

## Reading the proof

At order $rs$ a near coloring has one class of size $s-1$, one of size $s+1$, and all others of size $s$. A class is accessible if a directed path of single-vertex moves leads to the short class. Maximize the number $a$ of accessible classes and put $b=r-a$.

| Sections | Argument |
| --- | --- |
| 1–2 | Padding reduces all orders to multiples of $r$. Moving a single uncolored vertex produces the near coloring. |
| 3–5 | When $b=1$, switching balanced paths and choosing a matching forces $K_{3,2r-3}$. |
| 6–7 | Removing saturated exceptions and lifting colorings through deleted cliques gives the surplus of two in (7). The case $a=1$ is eliminated. |
| 8–10 | A convex cost compares exchanges through other classes. Lemma 8.1 separates successive saturated components. Figure 1 shows why an ordinary final insertion needs separate treatment. Section 9 and Figure 2 give the two-color stop and the replay of prescribed triangle deletions. |
| 11–12 | The paths to the vacancy restrict how many exchanges can be lost. Two witnesses per full accessible class and one vertex of the short class have a common neighbor. The single full class when $a=2$ needs just one surviving exit. |
| 13 | The minimum permits a permutation of the reserved vertices. Freeness at that minimum and a second count give the odd shores $2a-1$ and $2b+1$. |

## Reproduction

The bibliography and the two vector figures are in the LaTeX file. Build with Tectonic from the directory containing it.

```sh
tectonic --keep-logs main.tex
```

The program uses Python 3.9 or later and the standard library. It runs in a single process, takes no input files and reads its own source for the syntax audit.

```sh
set -eu
export OMP_NUM_THREADS=1
out=$(mktemp -d)
python3 -W error -I -B verify_kk_ore_equitable.py > "$out/normal"
python3 -W error -I -B -O verify_kk_ore_equitable.py > "$out/optimized"
cmp "$out/normal" "$out/optimized"
cat "$out/normal"
```

With CPython 3.9.7 both runs produced byte-identical output starting with `AST 0/0/0/0` and ending with `semantic negatives rejected 20` and `PASS`. The four counts cover dynamic execution or import calls, assertions, pass statements and bare exception handlers. The audit also rejects true division, floating or complex literals and imports outside its standard-library allowlist.

| Check | Coverage |
| --- | --- |
| Algebra | Symbolic coefficient comparisons for the two cases of (13) and the two lost-run polynomials. Exact rational checks of 54,694 cost profiles and 3,772 deficit profiles. |
| Small graphs and parity | All 32,768 labeled six-vertex graphs considered, including 13,349 satisfying the Ore bound for three colors. All 896 ordered biclique splits for $3\le r\le30$, with constructions for edge deletion, an isolate and doubled odd components. A further 168 pairs use distinct odd splits. |
| Local recoloring | 739,320 deficient set systems, 125,283 common clique lifts, 1,662 generated exchange chains decoded backwards, 11,464 prescribed path deletion orders and 22,928 substitutions of pendant pairs. |
| Access and reserves | All internal digraphs on one through four group names with all surviving exit sets. Finite reserve allocations and 78 colorable examples attaining the local bound. |

The graph families overlap. The program also exercises auxiliary matching and multigraph constructions. The induction, the general exchanges, the preservation of exits and membership in the minimizing families are proved in the manuscript. The program supplies finite tests and exact algebraic comparisons.

The SHA-256 digest of the common output is `e6c87d52aafda90bb601b08bc9653092907fbb84624362637b1d1f4939f30c8a`.

## Authors and citation

- [Qian Peng](https://orcid.org/0009-0009-2486-2485), corresponding author · [qianpeng@student.unimelb.edu.au](mailto:qianpeng@student.unimelb.edu.au)
- [Peiwei Wu](https://orcid.org/0009-0008-3096-1669)

MSC 2020 · 05C15. The [citation file](CITATION.cff) gives the preferred manuscript citation. The [deposit metadata](.zenodo.json) lists the related papers.

The manuscript, figures and documentation use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The verification program uses the [MIT License](LICENSE).
