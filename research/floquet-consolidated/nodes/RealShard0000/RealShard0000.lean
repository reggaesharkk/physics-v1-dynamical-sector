module
public import CenterBlock0000
import Chunk0000
import Chunk0002
import Chunk0004
import Chunk0006
import Chunk0008
import Chunk0010
import Chunk0012
import Chunk0014
import Chunk0016
import Chunk0018
import Chunk0020
import Chunk0022
import Chunk0024
import Chunk0026
import Chunk0028
import Chunk0030
import Chunk0032
import Chunk0034
import Chunk0036
import Chunk0038
import Chunk0040
import Chunk0042
import Chunk0044
import Chunk0046
import Chunk0048

public section
namespace FloquetRealShard.B0000
open FloquetBridge FloquetV45 FloquetReturnData.Block0000
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0000.certificate_0000
  · exact FloquetConcreteChunk.C0000.certificate_0001
  · exact FloquetConcreteChunk.C0002.certificate_0002
  · exact FloquetConcreteChunk.C0002.certificate_0003
  · exact FloquetConcreteChunk.C0004.certificate_0004
  · exact FloquetConcreteChunk.C0004.certificate_0005
  · exact FloquetConcreteChunk.C0006.certificate_0006
  · exact FloquetConcreteChunk.C0006.certificate_0007
  · exact FloquetConcreteChunk.C0008.certificate_0008
  · exact FloquetConcreteChunk.C0008.certificate_0009
  · exact FloquetConcreteChunk.C0010.certificate_0010
  · exact FloquetConcreteChunk.C0010.certificate_0011
  · exact FloquetConcreteChunk.C0012.certificate_0012
  · exact FloquetConcreteChunk.C0012.certificate_0013
  · exact FloquetConcreteChunk.C0014.certificate_0014
  · exact FloquetConcreteChunk.C0014.certificate_0015
  · exact FloquetConcreteChunk.C0016.certificate_0016
  · exact FloquetConcreteChunk.C0016.certificate_0017
  · exact FloquetConcreteChunk.C0018.certificate_0018
  · exact FloquetConcreteChunk.C0018.certificate_0019
  · exact FloquetConcreteChunk.C0020.certificate_0020
  · exact FloquetConcreteChunk.C0020.certificate_0021
  · exact FloquetConcreteChunk.C0022.certificate_0022
  · exact FloquetConcreteChunk.C0022.certificate_0023
  · exact FloquetConcreteChunk.C0024.certificate_0024
  · exact FloquetConcreteChunk.C0024.certificate_0025
  · exact FloquetConcreteChunk.C0026.certificate_0026
  · exact FloquetConcreteChunk.C0026.certificate_0027
  · exact FloquetConcreteChunk.C0028.certificate_0028
  · exact FloquetConcreteChunk.C0028.certificate_0029
  · exact FloquetConcreteChunk.C0030.certificate_0030
  · exact FloquetConcreteChunk.C0030.certificate_0031
  · exact FloquetConcreteChunk.C0032.certificate_0032
  · exact FloquetConcreteChunk.C0032.certificate_0033
  · exact FloquetConcreteChunk.C0034.certificate_0034
  · exact FloquetConcreteChunk.C0034.certificate_0035
  · exact FloquetConcreteChunk.C0036.certificate_0036
  · exact FloquetConcreteChunk.C0036.certificate_0037
  · exact FloquetConcreteChunk.C0038.certificate_0038
  · exact FloquetConcreteChunk.C0038.certificate_0039
  · exact FloquetConcreteChunk.C0040.certificate_0040
  · exact FloquetConcreteChunk.C0040.certificate_0041
  · exact FloquetConcreteChunk.C0042.certificate_0042
  · exact FloquetConcreteChunk.C0042.certificate_0043
  · exact FloquetConcreteChunk.C0044.certificate_0044
  · exact FloquetConcreteChunk.C0044.certificate_0045
  · exact FloquetConcreteChunk.C0046.certificate_0046
  · exact FloquetConcreteChunk.C0046.certificate_0047
  · exact FloquetConcreteChunk.C0048.certificate_0048
  · exact FloquetConcreteChunk.C0048.certificate_0049

#print axioms FloquetRealShard.B0000.certs
end
end FloquetRealShard.B0000
end
