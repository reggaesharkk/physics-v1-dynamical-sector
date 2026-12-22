module
public import CenterBlock0200
import Chunk0200
import Chunk0202
import Chunk0204
import Chunk0206
import Chunk0208
import Chunk0210
import Chunk0212
import Chunk0214
import Chunk0216
import Chunk0218
import Chunk0220
import Chunk0222
import Chunk0224
import Chunk0226
import Chunk0228
import Chunk0230
import Chunk0232
import Chunk0234
import Chunk0236
import Chunk0238
import Chunk0240
import Chunk0242
import Chunk0244
import Chunk0246
import Chunk0248

public section
namespace FloquetRealShard.B0200
open FloquetBridge FloquetV45 FloquetReturnData.Block0200
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0200.certificate_0200
  · exact FloquetConcreteChunk.C0200.certificate_0201
  · exact FloquetConcreteChunk.C0202.certificate_0202
  · exact FloquetConcreteChunk.C0202.certificate_0203
  · exact FloquetConcreteChunk.C0204.certificate_0204
  · exact FloquetConcreteChunk.C0204.certificate_0205
  · exact FloquetConcreteChunk.C0206.certificate_0206
  · exact FloquetConcreteChunk.C0206.certificate_0207
  · exact FloquetConcreteChunk.C0208.certificate_0208
  · exact FloquetConcreteChunk.C0208.certificate_0209
  · exact FloquetConcreteChunk.C0210.certificate_0210
  · exact FloquetConcreteChunk.C0210.certificate_0211
  · exact FloquetConcreteChunk.C0212.certificate_0212
  · exact FloquetConcreteChunk.C0212.certificate_0213
  · exact FloquetConcreteChunk.C0214.certificate_0214
  · exact FloquetConcreteChunk.C0214.certificate_0215
  · exact FloquetConcreteChunk.C0216.certificate_0216
  · exact FloquetConcreteChunk.C0216.certificate_0217
  · exact FloquetConcreteChunk.C0218.certificate_0218
  · exact FloquetConcreteChunk.C0218.certificate_0219
  · exact FloquetConcreteChunk.C0220.certificate_0220
  · exact FloquetConcreteChunk.C0220.certificate_0221
  · exact FloquetConcreteChunk.C0222.certificate_0222
  · exact FloquetConcreteChunk.C0222.certificate_0223
  · exact FloquetConcreteChunk.C0224.certificate_0224
  · exact FloquetConcreteChunk.C0224.certificate_0225
  · exact FloquetConcreteChunk.C0226.certificate_0226
  · exact FloquetConcreteChunk.C0226.certificate_0227
  · exact FloquetConcreteChunk.C0228.certificate_0228
  · exact FloquetConcreteChunk.C0228.certificate_0229
  · exact FloquetConcreteChunk.C0230.certificate_0230
  · exact FloquetConcreteChunk.C0230.certificate_0231
  · exact FloquetConcreteChunk.C0232.certificate_0232
  · exact FloquetConcreteChunk.C0232.certificate_0233
  · exact FloquetConcreteChunk.C0234.certificate_0234
  · exact FloquetConcreteChunk.C0234.certificate_0235
  · exact FloquetConcreteChunk.C0236.certificate_0236
  · exact FloquetConcreteChunk.C0236.certificate_0237
  · exact FloquetConcreteChunk.C0238.certificate_0238
  · exact FloquetConcreteChunk.C0238.certificate_0239
  · exact FloquetConcreteChunk.C0240.certificate_0240
  · exact FloquetConcreteChunk.C0240.certificate_0241
  · exact FloquetConcreteChunk.C0242.certificate_0242
  · exact FloquetConcreteChunk.C0242.certificate_0243
  · exact FloquetConcreteChunk.C0244.certificate_0244
  · exact FloquetConcreteChunk.C0244.certificate_0245
  · exact FloquetConcreteChunk.C0246.certificate_0246
  · exact FloquetConcreteChunk.C0246.certificate_0247
  · exact FloquetConcreteChunk.C0248.certificate_0248
  · exact FloquetConcreteChunk.C0248.certificate_0249

#print axioms FloquetRealShard.B0200.certs
end
end FloquetRealShard.B0200
end
