"""Print exact source spans at the preservation revision, including supporting definitions."""
import subprocess
import sys
from pathlib import Path

pin = 'dfb571ff830b527224f1af09b00c7cccfc3b7ab3'
A = 'Development/AutomorphicArithmetic/'
B = 'Development/AbelianVarietyTheory/'
F = 'Formalism/'
S = F+'AdmissibleDesigns/'
C = A+'CharacterBoxes/'
D = A+'ThickFrames/'
G = B+'Proofs/GlobalInterpolation/'
R = B+'Definitions/GlobalTwisting/'
P = B+'Definitions/AutomorphicMembership/'
Z = F+'GL3MeanSquares/GenusMeanAsymptotics/JacobiCharacterSums/'
spans = {
    'AR1': [(G+'ExistsRanksRankValFrame',45,47)],
    'AR2': [(G+'MPowFiveMulFMulLLe',40,40)],
    'AR3': [(B+'Proofs/IwasawaDecomposition/NormOneIffOfSqrt',128,138)],
    'AR4': [(C+'KitS',14,17),(C+'ObjCTrue',30,36),
            (R+'ValidForConstructedPointClassesEventuallyWorking',190,228),
            (R+'AuxiliaryPrimeMemAvoidedPrimes',49,70),(R+'AuxiliaryPrimeMemAvoidedPrimes',122,143)],
    'AR5': [(G+'NormPrimesImagQuadShortIntervalLowerBound',98,98),
            (B+'Definitions/Foundations/RayPrimes',40,46),(A+'ShortNorms/levelPrimeN',36,40)],
    'S1': [(S+'SelmerMatchFinal',20,28),(S+'CoefChangeRec',20,32),(S+'H1MapMemLcH1',217,248)],
    'S2': [(S+'CocZeroOfUnr',293,318),(S+'BlockTwistedCyclotomic',50,73)],
    'S3': [(S+'BlockTwistedCyclotomic',34,42),(S+'H1MapMemLocallyConstant',326,356)],
    'S4': [(S+'HigherColumnInvariantsBound',371,396),(S+'HigherColumnInvariantsBound',529,553)],
    'Z1': [(Z+'CountZDefs',12,42),(Z+'CountZMoll',79,79)],
    'Z2': [(Z+'CountZDefs',48,56),(Z+'CountZDefs',76,76),(Z+'CountZDetect',43,48)],
    'T1': [(A+'MeanSquareBounds/TwistPrim',9,18),(A+'MeanSquareBounds/IndUnique',7,11)],
    'T2': [(C+'PairGood',9,31),(A+'MeanSquareBounds/pairEx',112,116)],
    'M1': [(F+'SharpRestriction/DesignExistsOfChoices',12,12),
           (F+'SharpRestriction/GlobalSchurBounds/MainIn',51,52),(F+'PeriodIntegrals/Minkowski',5,11),
           (F+'PeriodIntegrals/MinkowskiQ',11,13),(F+'LocalRingCardinality/DataMink',6,8)],
    'M2': [(B+'Proofs/IwasawaDecomposition/DGamDvdOfMinkMult',29,39)],
    'G1': [(P+'OverIx',14,19),(P+'NotGeoClFalse',21,28)],
    'G2': [(F+'LocalToGlobal/LatticeGeometry/Inhabited',241,270)],
    'G3': [(A+'ThetaCorrespondence/ThetaPairLifts/ThirdPlaceSeries/RingSpecNormalisedCharacterEq',73,80)],
    'D1': [(D+'topsGroup',64,76),(F+'SubspaceCounting/GoodOrbitIntervalTileCondition',10,26)],
    'D2': [(D+'ThickFrame2Large',29,34),(F+'FrobeniusOrbits/HostThickExists',13,16)],
    'L1': [(A+'DedekindLFunctions/LandauTheorems/landauTails',80,82)],
    'L2': [(A+'PrimitiveCosets/Imports',8,19),(F+'SharpRestriction/RamificationFrobenius/TotientGaloisClasses/Window',7,33)]
}
if __name__ == '__main__':
    for label in sys.argv[2:] or spans:
        for stem, lo, hi in spans[label]:
            path = 'src/'+stem+'.lean'
            lines = subprocess.check_output(['git','-C',Path(sys.argv[1]),'show',pin+':'+path]).decode().splitlines()
            if not 1 <= lo <= hi <= len(lines):
                raise ValueError((label,path,hi,len(lines)))
            print(label, path, lo, hi)
            print(*lines[lo-1:hi],sep='\n')
