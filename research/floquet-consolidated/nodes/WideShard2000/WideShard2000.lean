module
public import CenterBlock2000
import WideChunk2000
import WideChunk2004
import WideChunk2008
import WideChunk2012
import WideChunk2016
import WideChunk2020
import WideChunk2024
import WideChunk2028
import WideChunk2032
import WideChunk2036
import WideChunk2040
import WideChunk2044
import WideChunk2048

public section
namespace FloquetWideShard.B2000
open FloquetBridge FloquetV45 FloquetReturnData.Block2000
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C2000.certificate_2000
  · exact FloquetConcreteChunk.C2000.certificate_2001
  · exact FloquetConcreteChunk.C2000.certificate_2002
  · exact FloquetConcreteChunk.C2000.certificate_2003
  · exact FloquetConcreteChunk.C2004.certificate_2004
  · exact FloquetConcreteChunk.C2004.certificate_2005
  · exact FloquetConcreteChunk.C2004.certificate_2006
  · exact FloquetConcreteChunk.C2004.certificate_2007
  · exact FloquetConcreteChunk.C2008.certificate_2008
  · exact FloquetConcreteChunk.C2008.certificate_2009
  · exact FloquetConcreteChunk.C2008.certificate_2010
  · exact FloquetConcreteChunk.C2008.certificate_2011
  · exact FloquetConcreteChunk.C2012.certificate_2012
  · exact FloquetConcreteChunk.C2012.certificate_2013
  · exact FloquetConcreteChunk.C2012.certificate_2014
  · exact FloquetConcreteChunk.C2012.certificate_2015
  · exact FloquetConcreteChunk.C2016.certificate_2016
  · exact FloquetConcreteChunk.C2016.certificate_2017
  · exact FloquetConcreteChunk.C2016.certificate_2018
  · exact FloquetConcreteChunk.C2016.certificate_2019
  · exact FloquetConcreteChunk.C2020.certificate_2020
  · exact FloquetConcreteChunk.C2020.certificate_2021
  · exact FloquetConcreteChunk.C2020.certificate_2022
  · exact FloquetConcreteChunk.C2020.certificate_2023
  · exact FloquetConcreteChunk.C2024.certificate_2024
  · exact FloquetConcreteChunk.C2024.certificate_2025
  · exact FloquetConcreteChunk.C2024.certificate_2026
  · exact FloquetConcreteChunk.C2024.certificate_2027
  · exact FloquetConcreteChunk.C2028.certificate_2028
  · exact FloquetConcreteChunk.C2028.certificate_2029
  · exact FloquetConcreteChunk.C2028.certificate_2030
  · exact FloquetConcreteChunk.C2028.certificate_2031
  · exact FloquetConcreteChunk.C2032.certificate_2032
  · exact FloquetConcreteChunk.C2032.certificate_2033
  · exact FloquetConcreteChunk.C2032.certificate_2034
  · exact FloquetConcreteChunk.C2032.certificate_2035
  · exact FloquetConcreteChunk.C2036.certificate_2036
  · exact FloquetConcreteChunk.C2036.certificate_2037
  · exact FloquetConcreteChunk.C2036.certificate_2038
  · exact FloquetConcreteChunk.C2036.certificate_2039
  · exact FloquetConcreteChunk.C2040.certificate_2040
  · exact FloquetConcreteChunk.C2040.certificate_2041
  · exact FloquetConcreteChunk.C2040.certificate_2042
  · exact FloquetConcreteChunk.C2040.certificate_2043
  · exact FloquetConcreteChunk.C2044.certificate_2044
  · exact FloquetConcreteChunk.C2044.certificate_2045
  · exact FloquetConcreteChunk.C2044.certificate_2046
  · exact FloquetConcreteChunk.C2044.certificate_2047
  · exact FloquetConcreteChunk.C2048.certificate_2048
  · exact FloquetConcreteChunk.C2048.certificate_2049

#print axioms FloquetWideShard.B2000.certs
end
end FloquetWideShard.B2000
end
