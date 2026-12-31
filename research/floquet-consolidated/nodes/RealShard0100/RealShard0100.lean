module
public import CenterBlock0100
import Chunk0100
import Chunk0102
import Chunk0104
import Chunk0106
import Chunk0108
import Chunk0110
import Chunk0112
import Chunk0114
import Chunk0116
import Chunk0118
import Chunk0120
import Chunk0122
import Chunk0124
import Chunk0126
import Chunk0128
import Chunk0130
import Chunk0132
import Chunk0134
import Chunk0136
import Chunk0138
import Chunk0140
import Chunk0142
import Chunk0144
import Chunk0146
import Chunk0148

public section
namespace FloquetRealShard.B0100
open FloquetBridge FloquetV45 FloquetReturnData.Block0100
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0100.certificate_0100
  · exact FloquetConcreteChunk.C0100.certificate_0101
  · exact FloquetConcreteChunk.C0102.certificate_0102
  · exact FloquetConcreteChunk.C0102.certificate_0103
  · exact FloquetConcreteChunk.C0104.certificate_0104
  · exact FloquetConcreteChunk.C0104.certificate_0105
  · exact FloquetConcreteChunk.C0106.certificate_0106
  · exact FloquetConcreteChunk.C0106.certificate_0107
  · exact FloquetConcreteChunk.C0108.certificate_0108
  · exact FloquetConcreteChunk.C0108.certificate_0109
  · exact FloquetConcreteChunk.C0110.certificate_0110
  · exact FloquetConcreteChunk.C0110.certificate_0111
  · exact FloquetConcreteChunk.C0112.certificate_0112
  · exact FloquetConcreteChunk.C0112.certificate_0113
  · exact FloquetConcreteChunk.C0114.certificate_0114
  · exact FloquetConcreteChunk.C0114.certificate_0115
  · exact FloquetConcreteChunk.C0116.certificate_0116
  · exact FloquetConcreteChunk.C0116.certificate_0117
  · exact FloquetConcreteChunk.C0118.certificate_0118
  · exact FloquetConcreteChunk.C0118.certificate_0119
  · exact FloquetConcreteChunk.C0120.certificate_0120
  · exact FloquetConcreteChunk.C0120.certificate_0121
  · exact FloquetConcreteChunk.C0122.certificate_0122
  · exact FloquetConcreteChunk.C0122.certificate_0123
  · exact FloquetConcreteChunk.C0124.certificate_0124
  · exact FloquetConcreteChunk.C0124.certificate_0125
  · exact FloquetConcreteChunk.C0126.certificate_0126
  · exact FloquetConcreteChunk.C0126.certificate_0127
  · exact FloquetConcreteChunk.C0128.certificate_0128
  · exact FloquetConcreteChunk.C0128.certificate_0129
  · exact FloquetConcreteChunk.C0130.certificate_0130
  · exact FloquetConcreteChunk.C0130.certificate_0131
  · exact FloquetConcreteChunk.C0132.certificate_0132
  · exact FloquetConcreteChunk.C0132.certificate_0133
  · exact FloquetConcreteChunk.C0134.certificate_0134
  · exact FloquetConcreteChunk.C0134.certificate_0135
  · exact FloquetConcreteChunk.C0136.certificate_0136
  · exact FloquetConcreteChunk.C0136.certificate_0137
  · exact FloquetConcreteChunk.C0138.certificate_0138
  · exact FloquetConcreteChunk.C0138.certificate_0139
  · exact FloquetConcreteChunk.C0140.certificate_0140
  · exact FloquetConcreteChunk.C0140.certificate_0141
  · exact FloquetConcreteChunk.C0142.certificate_0142
  · exact FloquetConcreteChunk.C0142.certificate_0143
  · exact FloquetConcreteChunk.C0144.certificate_0144
  · exact FloquetConcreteChunk.C0144.certificate_0145
  · exact FloquetConcreteChunk.C0146.certificate_0146
  · exact FloquetConcreteChunk.C0146.certificate_0147
  · exact FloquetConcreteChunk.C0148.certificate_0148
  · exact FloquetConcreteChunk.C0148.certificate_0149

#print axioms FloquetRealShard.B0100.certs
end
end FloquetRealShard.B0100
end
