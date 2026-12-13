module

public import Mathlib.Combinatorics.SimpleGraph.CompleteMultipartite
public import Mathlib.Combinatorics.SimpleGraph.Connectivity.Connected
public import Mathlib.Combinatorics.SimpleGraph.Finite

@[expose] public section

namespace KKOre.SpecGate
open SimpleGraph

/-- Exact textbook definition of an equitable `k`-coloring of a finite simple graph:
a proper coloring `c : V → Fin k` whose color-class sizes differ by at most `1`. -/
def IsEquitableColoring {V : Type*} [Fintype V] (G : SimpleGraph V) (k : ℕ) (c : V → Fin k) : Prop :=
  (∀ u v, G.Adj u v → c u ≠ c v) ∧
    ∀ i j : Fin k,
      (Finset.univ.filter (fun v => c v = i)).card ≤
        (Finset.univ.filter (fun v => c v = j)).card + 1

/-- Exact textbook Ore-degree bound `θ(G) ≤ k`: every edge `u ~ v` satisfies
`deg(u) + deg(v) ≤ k`. -/
def HasOreDegreeLe {V : Type*} [Fintype V] (G : SimpleGraph V) [DecidableRel G.Adj] (k : ℕ) : Prop :=
  ∀ u v : V, G.Adj u v → G.degree u + G.degree v ≤ k

/-- Exact statement of the Main Theorem (2008 Kierstead–Kostochka Conjecture 3):
For `r ≥ 3`, every finite simple graph `G` with `θ(G) ≤ 2r` admits an equitable `r`-coloring
unless some connected component of `G` is isomorphic to `K_{r+1}` or to `K_{m, 2r - m}`
for an odd integer `m` with `1 ≤ m ≤ 2r - 1`. -/
def kierstead_kostochka_ore.{u} : Prop :=
  ∀ {V : Type u} [Fintype V] (G : SimpleGraph V) [DecidableRel G.Adj] {r : ℕ},
    3 ≤ r →
    HasOreDegreeLe G (2 * r) →
    (∀ C : G.ConnectedComponent, ¬ Nonempty (G.induce C.supp ≃g completeGraph (Fin (r + 1)))) →
    (∀ C : G.ConnectedComponent, ∀ m : ℕ, Odd m → 1 ≤ m → m ≤ 2 * r - 1 →
      ¬ Nonempty (G.induce C.supp ≃g completeBipartiteGraph (Fin m) (Fin (2 * r - m)))) →
    ∃ c : V → Fin r, IsEquitableColoring G r c

/-- Exact statement of the Corollary (1994 Chen–Lih–Wu Conjecture, all `r ≥ 3`):
For `r ≥ 3`, every connected finite simple graph `G` with `Δ(G) ≤ r` admits an equitable
`r`-coloring unless `G ≃g K_{r+1}` or (`r` is odd and `G ≃g K_{r, r}`). -/
def chen_lih_wu.{u} : Prop :=
  ∀ {V : Type u} [Fintype V] (G : SimpleGraph V) [DecidableRel G.Adj] {r : ℕ},
    3 ≤ r →
    G.Connected →
    G.maxDegree ≤ r →
    ¬ Nonempty (G ≃g completeGraph (Fin (r + 1))) →
    (Odd r → ¬ Nonempty (G ≃g completeBipartiteGraph (Fin r) (Fin r))) →
    ∃ c : V → Fin r, IsEquitableColoring G r c

/-- Immediate corollary (2008 Kierstead–Kostochka Theorem 1):
For `r ≥ 2`, every finite simple graph `G` with `θ(G) ≤ 2r + 1` admits an equitable
`(r + 1)`-coloring. -/
def kierstead_kostochka_2008_thm1.{u} : Prop :=
  ∀ {V : Type u} [Fintype V] (G : SimpleGraph V) [DecidableRel G.Adj] {r : ℕ},
    2 ≤ r →
    HasOreDegreeLe G (2 * r + 1) →
    ∃ c : V → Fin (r + 1), IsEquitableColoring G (r + 1) c

end KKOre.SpecGate
