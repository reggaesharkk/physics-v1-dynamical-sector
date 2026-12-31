module
public import CenterBlock0150
import Chunk0150
import Chunk0152
import Chunk0154
import Chunk0156
import Chunk0158
import Chunk0160
import Chunk0162
import Chunk0164
import Chunk0166
import Chunk0168
import Chunk0170
import Chunk0172
import Chunk0174
import Chunk0176
import Chunk0178
import Chunk0180
import Chunk0182
import Chunk0184
import Chunk0186
import Chunk0188
import Chunk0190
import Chunk0192
import Chunk0194
import Chunk0196
import Chunk0198

public section
namespace FloquetRealShard.B0150
open FloquetBridge FloquetV45 FloquetReturnData.Block0150
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0150.certificate_0150
  · exact FloquetConcreteChunk.C0150.certificate_0151
  · exact FloquetConcreteChunk.C0152.certificate_0152
  · exact FloquetConcreteChunk.C0152.certificate_0153
  · exact FloquetConcreteChunk.C0154.certificate_0154
  · exact FloquetConcreteChunk.C0154.certificate_0155
  · exact FloquetConcreteChunk.C0156.certificate_0156
  · exact FloquetConcreteChunk.C0156.certificate_0157
  · exact FloquetConcreteChunk.C0158.certificate_0158
  · exact FloquetConcreteChunk.C0158.certificate_0159
  · exact FloquetConcreteChunk.C0160.certificate_0160
  · exact FloquetConcreteChunk.C0160.certificate_0161
  · exact FloquetConcreteChunk.C0162.certificate_0162
  · exact FloquetConcreteChunk.C0162.certificate_0163
  · exact FloquetConcreteChunk.C0164.certificate_0164
  · exact FloquetConcreteChunk.C0164.certificate_0165
  · exact FloquetConcreteChunk.C0166.certificate_0166
  · exact FloquetConcreteChunk.C0166.certificate_0167
  · exact FloquetConcreteChunk.C0168.certificate_0168
  · exact FloquetConcreteChunk.C0168.certificate_0169
  · exact FloquetConcreteChunk.C0170.certificate_0170
  · exact FloquetConcreteChunk.C0170.certificate_0171
  · exact FloquetConcreteChunk.C0172.certificate_0172
  · exact FloquetConcreteChunk.C0172.certificate_0173
  · exact FloquetConcreteChunk.C0174.certificate_0174
  · exact FloquetConcreteChunk.C0174.certificate_0175
  · exact FloquetConcreteChunk.C0176.certificate_0176
  · exact FloquetConcreteChunk.C0176.certificate_0177
  · exact FloquetConcreteChunk.C0178.certificate_0178
  · exact FloquetConcreteChunk.C0178.certificate_0179
  · exact FloquetConcreteChunk.C0180.certificate_0180
  · exact FloquetConcreteChunk.C0180.certificate_0181
  · exact FloquetConcreteChunk.C0182.certificate_0182
  · exact FloquetConcreteChunk.C0182.certificate_0183
  · exact FloquetConcreteChunk.C0184.certificate_0184
  · exact FloquetConcreteChunk.C0184.certificate_0185
  · exact FloquetConcreteChunk.C0186.certificate_0186
  · exact FloquetConcreteChunk.C0186.certificate_0187
  · exact FloquetConcreteChunk.C0188.certificate_0188
  · exact FloquetConcreteChunk.C0188.certificate_0189
  · exact FloquetConcreteChunk.C0190.certificate_0190
  · exact FloquetConcreteChunk.C0190.certificate_0191
  · exact FloquetConcreteChunk.C0192.certificate_0192
  · exact FloquetConcreteChunk.C0192.certificate_0193
  · exact FloquetConcreteChunk.C0194.certificate_0194
  · exact FloquetConcreteChunk.C0194.certificate_0195
  · exact FloquetConcreteChunk.C0196.certificate_0196
  · exact FloquetConcreteChunk.C0196.certificate_0197
  · exact FloquetConcreteChunk.C0198.certificate_0198
  · exact FloquetConcreteChunk.C0198.certificate_0199

#print axioms FloquetRealShard.B0150.certs
end
end FloquetRealShard.B0150
end
