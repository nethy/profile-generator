import math

from .. import illuminant
from .color_profile import ColorProfile

REC2020_XY = [[0.708, 0.292], [0.170, 0.797], [0.131, 0.046]]


def gamma(x: float) -> float:
    if x <= 0.0181:
        return 4.5 * x
    else:
        return 1.0993 * math.exp(math.log(x) * 0.45) - 0.0993


def inverse_gamma(x: float) -> float:
    if x <= 0.0181 * 4.5:
        return x / 4.5
    else:
        return math.exp(math.log((x + 0.0993) / 1.0993) / 0.45)


REC2020 = ColorProfile(
    [
        [0.6369703046849441, 0.14461882533127943, 0.16884092195472122],
        [0.26270526690396, 0.6780070811119394, 0.059287651984100576],
        [4.9942e-17, 0.028073066093718877, 1.0607334257155385],
    ],
    [
        [1.716618156705284, -0.3556639400702605, -0.25336140617880953],
        [-0.6666754926997714, 1.6164597562720484, 0.015768336276009525],
        [0.017644042052316962, -0.04278075949671391, 0.9423266112117327],
    ],
    illuminant.D65_XYZ,
    gamma,
    inverse_gamma,
)
