module
public import CenterBlock0700
import WideChunk0700
import WideChunk0704
import WideChunk0708
import WideChunk0712
import WideChunk0716
import WideChunk0720
import WideChunk0724
import WideChunk0728
import WideChunk0732
import WideChunk0736
import WideChunk0740
import WideChunk0744
import WideChunk0748

public section
namespace FloquetWideShard.B0700
open FloquetBridge FloquetV45 FloquetReturnData.Block0700
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0700.certificate_0700
  · exact FloquetConcreteChunk.C0700.certificate_0701
  · exact FloquetConcreteChunk.C0700.certificate_0702
  · exact FloquetConcreteChunk.C0700.certificate_0703
  · exact FloquetConcreteChunk.C0704.certificate_0704
  · exact FloquetConcreteChunk.C0704.certificate_0705
  · exact FloquetConcreteChunk.C0704.certificate_0706
  · exact FloquetConcreteChunk.C0704.certificate_0707
  · exact FloquetConcreteChunk.C0708.certificate_0708
  · exact FloquetConcreteChunk.C0708.certificate_0709
  · exact FloquetConcreteChunk.C0708.certificate_0710
  · exact FloquetConcreteChunk.C0708.certificate_0711
  · exact FloquetConcreteChunk.C0712.certificate_0712
  · exact FloquetConcreteChunk.C0712.certificate_0713
  · exact FloquetConcreteChunk.C0712.certificate_0714
  · exact FloquetConcreteChunk.C0712.certificate_0715
  · exact FloquetConcreteChunk.C0716.certificate_0716
  · exact FloquetConcreteChunk.C0716.certificate_0717
  · exact FloquetConcreteChunk.C0716.certificate_0718
  · exact FloquetConcreteChunk.C0716.certificate_0719
  · exact FloquetConcreteChunk.C0720.certificate_0720
  · exact FloquetConcreteChunk.C0720.certificate_0721
  · exact FloquetConcreteChunk.C0720.certificate_0722
  · exact FloquetConcreteChunk.C0720.certificate_0723
  · exact FloquetConcreteChunk.C0724.certificate_0724
  · exact FloquetConcreteChunk.C0724.certificate_0725
  · exact FloquetConcreteChunk.C0724.certificate_0726
  · exact FloquetConcreteChunk.C0724.certificate_0727
  · exact FloquetConcreteChunk.C0728.certificate_0728
  · exact FloquetConcreteChunk.C0728.certificate_0729
  · exact FloquetConcreteChunk.C0728.certificate_0730
  · exact FloquetConcreteChunk.C0728.certificate_0731
  · exact FloquetConcreteChunk.C0732.certificate_0732
  · exact FloquetConcreteChunk.C0732.certificate_0733
  · exact FloquetConcreteChunk.C0732.certificate_0734
  · exact FloquetConcreteChunk.C0732.certificate_0735
  · exact FloquetConcreteChunk.C0736.certificate_0736
  · exact FloquetConcreteChunk.C0736.certificate_0737
  · exact FloquetConcreteChunk.C0736.certificate_0738
  · exact FloquetConcreteChunk.C0736.certificate_0739
  · exact FloquetConcreteChunk.C0740.certificate_0740
  · exact FloquetConcreteChunk.C0740.certificate_0741
  · exact FloquetConcreteChunk.C0740.certificate_0742
  · exact FloquetConcreteChunk.C0740.certificate_0743
  · exact FloquetConcreteChunk.C0744.certificate_0744
  · exact FloquetConcreteChunk.C0744.certificate_0745
  · exact FloquetConcreteChunk.C0744.certificate_0746
  · exact FloquetConcreteChunk.C0744.certificate_0747
  · exact FloquetConcreteChunk.C0748.certificate_0748
  · exact FloquetConcreteChunk.C0748.certificate_0749

#print axioms FloquetWideShard.B0700.certs
end
end FloquetWideShard.B0700
end
