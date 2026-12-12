# Proof of the Kierstead–Kostochka Ore-Type Equitable Coloring Conjecture

**Peiwei Wu and Qian Peng** · Version 1.1.0 · December 12, 2026  
[Read the preprint](main.pdf) · [LaTeX source](main.tex) · [Supplementary Python program](verify_kk_ore_equitable.py)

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

MSC 2020 · 05C15. The [citation file](CITATION.cff) gives the preferred manuscript citation. The [deposit metadata](.zenodo.json) lists the related papers.

The manuscript, figures and documentation use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The verification program uses the [MIT License](LICENSE).
