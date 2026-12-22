module
public import CenterBlock0950
import WideChunk0950
import WideChunk0952
import WideChunk0956
import WideChunk0960
import WideChunk0964
import WideChunk0968
import WideChunk0972
import WideChunk0976
import WideChunk0980
import WideChunk0984
import WideChunk0988
import WideChunk0992
import WideChunk0996

public section
namespace FloquetWideShard.B0950
open FloquetBridge FloquetV45 FloquetReturnData.Block0950
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0950.certificate_0950
  · exact FloquetConcreteChunk.C0950.certificate_0951
  · exact FloquetConcreteChunk.C0952.certificate_0952
  · exact FloquetConcreteChunk.C0952.certificate_0953
  · exact FloquetConcreteChunk.C0952.certificate_0954
  · exact FloquetConcreteChunk.C0952.certificate_0955
  · exact FloquetConcreteChunk.C0956.certificate_0956
  · exact FloquetConcreteChunk.C0956.certificate_0957
  · exact FloquetConcreteChunk.C0956.certificate_0958
  · exact FloquetConcreteChunk.C0956.certificate_0959
  · exact FloquetConcreteChunk.C0960.certificate_0960
  · exact FloquetConcreteChunk.C0960.certificate_0961
  · exact FloquetConcreteChunk.C0960.certificate_0962
  · exact FloquetConcreteChunk.C0960.certificate_0963
  · exact FloquetConcreteChunk.C0964.certificate_0964
  · exact FloquetConcreteChunk.C0964.certificate_0965
  · exact FloquetConcreteChunk.C0964.certificate_0966
  · exact FloquetConcreteChunk.C0964.certificate_0967
  · exact FloquetConcreteChunk.C0968.certificate_0968
  · exact FloquetConcreteChunk.C0968.certificate_0969
  · exact FloquetConcreteChunk.C0968.certificate_0970
  · exact FloquetConcreteChunk.C0968.certificate_0971
  · exact FloquetConcreteChunk.C0972.certificate_0972
  · exact FloquetConcreteChunk.C0972.certificate_0973
  · exact FloquetConcreteChunk.C0972.certificate_0974
  · exact FloquetConcreteChunk.C0972.certificate_0975
  · exact FloquetConcreteChunk.C0976.certificate_0976
  · exact FloquetConcreteChunk.C0976.certificate_0977
  · exact FloquetConcreteChunk.C0976.certificate_0978
  · exact FloquetConcreteChunk.C0976.certificate_0979
  · exact FloquetConcreteChunk.C0980.certificate_0980
  · exact FloquetConcreteChunk.C0980.certificate_0981
  · exact FloquetConcreteChunk.C0980.certificate_0982
  · exact FloquetConcreteChunk.C0980.certificate_0983
  · exact FloquetConcreteChunk.C0984.certificate_0984
  · exact FloquetConcreteChunk.C0984.certificate_0985
  · exact FloquetConcreteChunk.C0984.certificate_0986
  · exact FloquetConcreteChunk.C0984.certificate_0987
  · exact FloquetConcreteChunk.C0988.certificate_0988
  · exact FloquetConcreteChunk.C0988.certificate_0989
  · exact FloquetConcreteChunk.C0988.certificate_0990
  · exact FloquetConcreteChunk.C0988.certificate_0991
  · exact FloquetConcreteChunk.C0992.certificate_0992
  · exact FloquetConcreteChunk.C0992.certificate_0993
  · exact FloquetConcreteChunk.C0992.certificate_0994
  · exact FloquetConcreteChunk.C0992.certificate_0995
  · exact FloquetConcreteChunk.C0996.certificate_0996
  · exact FloquetConcreteChunk.C0996.certificate_0997
  · exact FloquetConcreteChunk.C0996.certificate_0998
  · exact FloquetConcreteChunk.C0996.certificate_0999

#print axioms FloquetWideShard.B0950.certs
end
end FloquetWideShard.B0950
end
