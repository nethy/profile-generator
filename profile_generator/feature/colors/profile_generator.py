"""
RawTherapee CIECAM chromaticity, saturation, colorfulness function

f(x) = (1-p/100) * x + p/100 * (1-(1-x)^4))

f'(x) = 1-p/100 + p/100 * 4(1-x)^3
f'(0) = 1-p/100 + 4p/100 = 1 + 3p/100

p = 100*(f'(0)-1)/3
"""

import math
from collections.abc import Mapping
from functools import cache
from typing import Final

from profile_generator.main.profile_params import ProfileParams
from profile_generator.model.view import raw_therapee
from profile_generator.unit import Curve, curve

from .grading.profile_generator import generate as generate_grading


def generate(profile_params: ProfileParams, exclude_default: bool) -> Mapping[str, str]:
    return {
        **_get_vibrance(profile_params, exclude_default),
        **generate_grading(profile_params, exclude_default),
    }


_MAX_VIBRANCE: Final = 10


def _get_vibrance(
    profile_params: ProfileParams, exclude_default: bool
) -> Mapping[str, str]:
    vibrance_params = profile_params.colors.vibrance
    if exclude_default and not vibrance_params.is_set:
        return {}

    gain = vibrance_params.value
    vibrance = 1 + gain / _MAX_VIBRANCE
    cc_curve = _get_reinhard_curve(vibrance)
    cc_points = (
        raw_therapee.present_curve(
            raw_therapee.CurveType.FLEXIBLE, curve.as_points(cc_curve)
        )
        if vibrance > 1.0
        else raw_therapee.present_linear_curve()
    )

    return {
        "CCCurve": cc_points,
    }


@cache
def _get_reinhard_curve(vibrance: float) -> Curve:
    def leinard(x: float) -> float:
        return (
            vibrance
            * x
            / (1 + vibrance * x)
            * (1 + vibrance * x / math.pow(vibrance, 2))
        )

    return leinard
