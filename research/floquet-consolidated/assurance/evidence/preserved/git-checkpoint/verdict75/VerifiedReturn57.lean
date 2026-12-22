module
public import ReturnLedger72
import CertGroup0000
import CertGroup0200
import CertGroup0400
import CertGroup0600
import CertGroup0800
import CertGroup1000
import CertGroup1200
import CertGroup1400
import CertGroup1600
import CertGroup1800
import CertGroup2000
import CertGroup2200

public section
set_option autoImplicit false
namespace FloquetConcreteLedger
open FloquetV45 FloquetReturnData
noncomputable section
set_option maxHeartbeats 20000000

theorem verified_floquet_return :
    sectionPeriodicReturnSimpleConclusion ((2400:ℝ)*FloquetBridge.nominalTime) := by
  apply concrete_return_if_steps
  intro b hb
  have h : b / 4 < 12 := by omega
  generalize hg : b / 4 = g at h
  have hl : 4*g ≤ b := by omega
  have hu : b < 4*g+4 := by omega
  interval_cases g
  · exact FloquetCertGroup.G0000.certs b hl hu
  · exact FloquetCertGroup.G0200.certs b hl hu
  · exact FloquetCertGroup.G0400.certs b hl hu
  · exact FloquetCertGroup.G0600.certs b hl hu
  · exact FloquetCertGroup.G0800.certs b hl hu
  · exact FloquetCertGroup.G1000.certs b hl hu
  · exact FloquetCertGroup.G1200.certs b hl hu
  · exact FloquetCertGroup.G1400.certs b hl hu
  · exact FloquetCertGroup.G1600.certs b hl hu
  · exact FloquetCertGroup.G1800.certs b hl hu
  · exact FloquetCertGroup.G2000.certs b hl hu
  · exact FloquetCertGroup.G2200.certs b hl hu

#print axioms verified_floquet_return
end
end FloquetConcreteLedger
end
