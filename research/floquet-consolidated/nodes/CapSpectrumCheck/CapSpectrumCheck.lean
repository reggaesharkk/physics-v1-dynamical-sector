module
public import ReturnData
public import VariationalRemainder
public import CertifiedFloquet

@[expose] public section


/-! Integer bounds for the return-cap correction in the e=20 configuration. -/
namespace FloquetReturnData
open FloquetV45 FloquetBridge

def capE : FloquetV45.Iv := (S, S + (S + 999) / 1000)
def capN : Mat := mm (remainderMatrix capE) finalW

theorem cap_transverse_check : transverseRowCheck capN capG := by
  unfold transverseRowCheck
  decide +kernel

#print axioms cap_transverse_check
end FloquetReturnData
end
