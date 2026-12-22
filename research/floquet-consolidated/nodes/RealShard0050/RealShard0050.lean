module
public import CenterBlock0050
import Chunk0050
import Chunk0052
import Chunk0054
import Chunk0056
import Chunk0058
import Chunk0060
import Chunk0062
import Chunk0064
import Chunk0066
import Chunk0068
import Chunk0070
import Chunk0072
import Chunk0074
import Chunk0076
import Chunk0078
import Chunk0080
import Chunk0082
import Chunk0084
import Chunk0086
import Chunk0088
import Chunk0090
import Chunk0092
import Chunk0094
import Chunk0096
import Chunk0098

public section
namespace FloquetRealShard.B0050
open FloquetBridge FloquetV45 FloquetReturnData.Block0050
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0050.certificate_0050
  · exact FloquetConcreteChunk.C0050.certificate_0051
  · exact FloquetConcreteChunk.C0052.certificate_0052
  · exact FloquetConcreteChunk.C0052.certificate_0053
  · exact FloquetConcreteChunk.C0054.certificate_0054
  · exact FloquetConcreteChunk.C0054.certificate_0055
  · exact FloquetConcreteChunk.C0056.certificate_0056
  · exact FloquetConcreteChunk.C0056.certificate_0057
  · exact FloquetConcreteChunk.C0058.certificate_0058
  · exact FloquetConcreteChunk.C0058.certificate_0059
  · exact FloquetConcreteChunk.C0060.certificate_0060
  · exact FloquetConcreteChunk.C0060.certificate_0061
  · exact FloquetConcreteChunk.C0062.certificate_0062
  · exact FloquetConcreteChunk.C0062.certificate_0063
  · exact FloquetConcreteChunk.C0064.certificate_0064
  · exact FloquetConcreteChunk.C0064.certificate_0065
  · exact FloquetConcreteChunk.C0066.certificate_0066
  · exact FloquetConcreteChunk.C0066.certificate_0067
  · exact FloquetConcreteChunk.C0068.certificate_0068
  · exact FloquetConcreteChunk.C0068.certificate_0069
  · exact FloquetConcreteChunk.C0070.certificate_0070
  · exact FloquetConcreteChunk.C0070.certificate_0071
  · exact FloquetConcreteChunk.C0072.certificate_0072
  · exact FloquetConcreteChunk.C0072.certificate_0073
  · exact FloquetConcreteChunk.C0074.certificate_0074
  · exact FloquetConcreteChunk.C0074.certificate_0075
  · exact FloquetConcreteChunk.C0076.certificate_0076
  · exact FloquetConcreteChunk.C0076.certificate_0077
  · exact FloquetConcreteChunk.C0078.certificate_0078
  · exact FloquetConcreteChunk.C0078.certificate_0079
  · exact FloquetConcreteChunk.C0080.certificate_0080
  · exact FloquetConcreteChunk.C0080.certificate_0081
  · exact FloquetConcreteChunk.C0082.certificate_0082
  · exact FloquetConcreteChunk.C0082.certificate_0083
  · exact FloquetConcreteChunk.C0084.certificate_0084
  · exact FloquetConcreteChunk.C0084.certificate_0085
  · exact FloquetConcreteChunk.C0086.certificate_0086
  · exact FloquetConcreteChunk.C0086.certificate_0087
  · exact FloquetConcreteChunk.C0088.certificate_0088
  · exact FloquetConcreteChunk.C0088.certificate_0089
  · exact FloquetConcreteChunk.C0090.certificate_0090
  · exact FloquetConcreteChunk.C0090.certificate_0091
  · exact FloquetConcreteChunk.C0092.certificate_0092
  · exact FloquetConcreteChunk.C0092.certificate_0093
  · exact FloquetConcreteChunk.C0094.certificate_0094
  · exact FloquetConcreteChunk.C0094.certificate_0095
  · exact FloquetConcreteChunk.C0096.certificate_0096
  · exact FloquetConcreteChunk.C0096.certificate_0097
  · exact FloquetConcreteChunk.C0098.certificate_0098
  · exact FloquetConcreteChunk.C0098.certificate_0099

#print axioms FloquetRealShard.B0050.certs
end
end FloquetRealShard.B0050
end
