import ConcreteLedger28
import RealBind0165

/-! Integrate the five checked real steps into the concrete stability theorem. -/
namespace FloquetConcreteLedger
open FloquetBridge FloquetV45 FloquetReturnData
noncomputable section
set_option maxHeartbeats 20000000

theorem concrete_if_remaining
    (rest : ∀ b < 48, ∀ i < 50, ¬ (b = 3 ∧ 15 ≤ i ∧ i < 20) →
      StepCertificate (steps b i).X (frames b i).C (steps b i).E (steps b i).U nominalTime) :
    sectionPeriodicSimpleConclusion ((2400:ℝ)*nominalTime) := by
  apply concrete_if_steps
  intro b hb i hi
  by_cases h : b = 3 ∧ 15 ≤ i ∧ i < 20
  · obtain ⟨rfl, hlo, hhi⟩ := h
    have he : i = 15 ∨ i = 16 ∨ i = 17 ∨ i = 18 ∨ i = 19 := by omega
    rcases he with h|h|h|h|h <;> subst i
    · exact FloquetConcreteBatch.B0165.certificate_0165
    · exact FloquetConcreteBatch.B0165.certificate_0166
    · exact FloquetConcreteBatch.B0165.certificate_0167
    · exact FloquetConcreteBatch.B0165.certificate_0168
    · exact FloquetConcreteBatch.B0165.certificate_0169
  · exact rest b hb i hi h

#print axioms concrete_if_remaining
end
end FloquetConcreteLedger
