module
public import IntervalHyperbolic
public import IntervalCorrespondence
public import WallCertificate

@[expose] public section


/-! The V45 integer field encloses the real e=20 vector field with its
concrete wall coefficient, provided the two input intervals are within the
range of the verified exponential evaluator. -/
namespace FloquetBridge

noncomputable section

theorem wall_field_sound (X : FloquetV45.Vec) (g h i : ℝ)
    (hg : Contains FloquetV45.S (FloquetV45.atV X 0) g)
    (hh : Contains FloquetV45.S (FloquetV45.atV X 1) h)
    (hi : Contains FloquetV45.S (FloquetV45.atV X 2) i)
    (hhl : 2*|(FloquetV45.atV X 1).1| ≤ (FloquetV45.S/2)*2^32)
    (hhu : 2*|(FloquetV45.atV X 1).2| ≤ (FloquetV45.S/2)*2^32)
    (hil : 2*|(FloquetV45.atV X 2).1| ≤ (FloquetV45.S/2)*2^32)
    (hiu : 2*|(FloquetV45.atV X 2).2| ≤ (FloquetV45.S/2)*2^32) :
    Contains FloquetV45.S (FloquetV45.atV (FloquetV45.field X FloquetV45.wallR) 0) (f1 g i) ∧
    Contains FloquetV45.S (FloquetV45.atV (FloquetV45.field X FloquetV45.wallR) 1) (hd wall g h) ∧
    Contains FloquetV45.S (FloquetV45.atV (FloquetV45.field X FloquetV45.wallR) 2) (f3 wall g h i) :=
  field_interval_sound X FloquetV45.wallR g h i wall hg hh hi wall_certificate
    (tanhI_sound hh hhl hhu) (tanhI_sound hi hil hiu)

#print axioms wall_field_sound
end
end FloquetBridge
end
