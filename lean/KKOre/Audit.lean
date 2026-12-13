module

public import KKOre.Main

/-!
# Independent Spec-Gate & Audit Bundle (`KKOre.Audit`)

Verifies by definitional equality (`rfl`) that the exported theorems in `KKOre.Main` match
the exact expanded textbook definitions (proper coloring, equitable color-class sizes differing
by at most `1`, Ore degree bound `deg(u) + deg(v) ≤ k`, and excluded components `K_{r+1}` and
`K_{m, 2r - m}`), bundles all three results, and audits all exported targets.
-/

@[expose] public section

open SimpleGraph

namespace KKOre.Audit

/-- Definitional spec-gate for the Main Theorem (2008 Kierstead–Kostochka Conjecture 3):
equates `KKOre.SpecGate.kierstead_kostochka_ore.{u}` with the full expanded textbook statement
by `rfl`. -/
theorem spec_gate_kierstead_kostochka_ore.{u} :
    KKOre.SpecGate.kierstead_kostochka_ore.{u} =
      (∀ {V : Type u} [Fintype V] (G : SimpleGraph V) [DecidableRel G.Adj] {r : ℕ},
        3 ≤ r →
        (∀ u v : V, G.Adj u v → G.degree u + G.degree v ≤ 2 * r) →
        (∀ C : G.ConnectedComponent, ¬ Nonempty (G.induce C.supp ≃g completeGraph (Fin (r + 1)))) →
        (∀ C : G.ConnectedComponent, ∀ m : ℕ, Odd m → 1 ≤ m → m ≤ 2 * r - 1 →
          ¬ Nonempty (G.induce C.supp ≃g completeBipartiteGraph (Fin m) (Fin (2 * r - m)))) →
        ∃ c : V → Fin r,
          (∀ u v, G.Adj u v → c u ≠ c v) ∧
            ∀ i j : Fin r,
              (Finset.univ.filter (fun v => c v = i)).card ≤
                (Finset.univ.filter (fun v => c v = j)).card + 1) :=
  rfl

/-- Definitional spec-gate for the 1994 Chen–Lih–Wu Conjecture (`r ≥ 3`):
equates `KKOre.SpecGate.chen_lih_wu.{u}` with the full expanded textbook statement by `rfl`. -/
theorem spec_gate_chen_lih_wu.{u} :
    KKOre.SpecGate.chen_lih_wu.{u} =
      (∀ {V : Type u} [Fintype V] (G : SimpleGraph V) [DecidableRel G.Adj] {r : ℕ},
        3 ≤ r →
        G.Connected →
        G.maxDegree ≤ r →
        ¬ Nonempty (G ≃g completeGraph (Fin (r + 1))) →
        (Odd r → ¬ Nonempty (G ≃g completeBipartiteGraph (Fin r) (Fin r))) →
        ∃ c : V → Fin r,
          (∀ u v, G.Adj u v → c u ≠ c v) ∧
            ∀ i j : Fin r,
              (Finset.univ.filter (fun v => c v = i)).card ≤
                (Finset.univ.filter (fun v => c v = j)).card + 1) :=
  rfl

/-- Definitional spec-gate for 2008 Kierstead–Kostochka Theorem 1:
equates `KKOre.SpecGate.kierstead_kostochka_2008_thm1.{u}` with the full expanded textbook
statement by `rfl`. -/
theorem spec_gate_kierstead_kostochka_2008_thm1.{u} :
    KKOre.SpecGate.kierstead_kostochka_2008_thm1.{u} =
      (∀ {V : Type u} [Fintype V] (G : SimpleGraph V) [DecidableRel G.Adj] {r : ℕ},
        2 ≤ r →
        (∀ u v : V, G.Adj u v → G.degree u + G.degree v ≤ 2 * r + 1) →
        ∃ c : V → Fin (r + 1),
          (∀ u v, G.Adj u v → c u ≠ c v) ∧
            ∀ i j : Fin (r + 1),
              (Finset.univ.filter (fun v => c v = i)).card ≤
                (Finset.univ.filter (fun v => c v = j)).card + 1) :=
  rfl

/-- Combined verification bundle of all three main results. -/
theorem verified_bundle.{u} :
    KKOre.SpecGate.kierstead_kostochka_ore.{u} ∧
    KKOre.SpecGate.chen_lih_wu.{u} ∧
    KKOre.SpecGate.kierstead_kostochka_2008_thm1.{u} :=
  ⟨KKOre.kierstead_kostochka_ore.{u},
   KKOre.chen_lih_wu.{u},
   KKOre.kierstead_kostochka_2008_thm1.{u}⟩

end KKOre.Audit

#print axioms KKOre.kierstead_kostochka_ore
#print axioms KKOre.chen_lih_wu
#print axioms KKOre.kierstead_kostochka_2008_thm1
#print axioms KKOre.Audit.spec_gate_kierstead_kostochka_ore
#print axioms KKOre.Audit.spec_gate_chen_lih_wu
#print axioms KKOre.Audit.spec_gate_kierstead_kostochka_2008_thm1
#print axioms KKOre.Audit.verified_bundle
