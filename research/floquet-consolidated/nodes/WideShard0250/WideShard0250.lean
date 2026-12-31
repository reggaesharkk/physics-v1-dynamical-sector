module
public import CenterBlock0250
import WideChunk0250
import WideChunk0252
import WideChunk0256
import WideChunk0260
import WideChunk0264
import WideChunk0268
import WideChunk0272
import WideChunk0276
import WideChunk0280
import WideChunk0284
import WideChunk0288
import WideChunk0292
import WideChunk0296

public section
namespace FloquetWideShard.B0250
open FloquetBridge FloquetV45 FloquetReturnData.Block0250
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0250.certificate_0250
  · exact FloquetConcreteChunk.C0250.certificate_0251
  · exact FloquetConcreteChunk.C0252.certificate_0252
  · exact FloquetConcreteChunk.C0252.certificate_0253
  · exact FloquetConcreteChunk.C0252.certificate_0254
  · exact FloquetConcreteChunk.C0252.certificate_0255
  · exact FloquetConcreteChunk.C0256.certificate_0256
  · exact FloquetConcreteChunk.C0256.certificate_0257
  · exact FloquetConcreteChunk.C0256.certificate_0258
  · exact FloquetConcreteChunk.C0256.certificate_0259
  · exact FloquetConcreteChunk.C0260.certificate_0260
  · exact FloquetConcreteChunk.C0260.certificate_0261
  · exact FloquetConcreteChunk.C0260.certificate_0262
  · exact FloquetConcreteChunk.C0260.certificate_0263
  · exact FloquetConcreteChunk.C0264.certificate_0264
  · exact FloquetConcreteChunk.C0264.certificate_0265
  · exact FloquetConcreteChunk.C0264.certificate_0266
  · exact FloquetConcreteChunk.C0264.certificate_0267
  · exact FloquetConcreteChunk.C0268.certificate_0268
  · exact FloquetConcreteChunk.C0268.certificate_0269
  · exact FloquetConcreteChunk.C0268.certificate_0270
  · exact FloquetConcreteChunk.C0268.certificate_0271
  · exact FloquetConcreteChunk.C0272.certificate_0272
  · exact FloquetConcreteChunk.C0272.certificate_0273
  · exact FloquetConcreteChunk.C0272.certificate_0274
  · exact FloquetConcreteChunk.C0272.certificate_0275
  · exact FloquetConcreteChunk.C0276.certificate_0276
  · exact FloquetConcreteChunk.C0276.certificate_0277
  · exact FloquetConcreteChunk.C0276.certificate_0278
  · exact FloquetConcreteChunk.C0276.certificate_0279
  · exact FloquetConcreteChunk.C0280.certificate_0280
  · exact FloquetConcreteChunk.C0280.certificate_0281
  · exact FloquetConcreteChunk.C0280.certificate_0282
  · exact FloquetConcreteChunk.C0280.certificate_0283
  · exact FloquetConcreteChunk.C0284.certificate_0284
  · exact FloquetConcreteChunk.C0284.certificate_0285
  · exact FloquetConcreteChunk.C0284.certificate_0286
  · exact FloquetConcreteChunk.C0284.certificate_0287
  · exact FloquetConcreteChunk.C0288.certificate_0288
  · exact FloquetConcreteChunk.C0288.certificate_0289
  · exact FloquetConcreteChunk.C0288.certificate_0290
  · exact FloquetConcreteChunk.C0288.certificate_0291
  · exact FloquetConcreteChunk.C0292.certificate_0292
  · exact FloquetConcreteChunk.C0292.certificate_0293
  · exact FloquetConcreteChunk.C0292.certificate_0294
  · exact FloquetConcreteChunk.C0292.certificate_0295
  · exact FloquetConcreteChunk.C0296.certificate_0296
  · exact FloquetConcreteChunk.C0296.certificate_0297
  · exact FloquetConcreteChunk.C0296.certificate_0298
  · exact FloquetConcreteChunk.C0296.certificate_0299

#print axioms FloquetWideShard.B0250.certs
end
end FloquetWideShard.B0250
end
