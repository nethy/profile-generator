"""
RawTherapee LCH Curves:

lab_hue in -pi..pi
rgb_hue in   0..1

On the UI the hue is in rgb hue.

CH curve:
    C = (1 + (f(h) - 0.5) * 2) * c
    f(h) = (C/c-1)/2+0.5

HH curve:
    H =(f(h)-0.5)*1.7+h
    f(h) = (H-h)/1.7+0.5

LH curve:
    f(h) > 0.5
        x = (f(h) - 0.5) * 2
        L = (1-x)*l+x*(1-(1-l)^4)
        L' = 1-x+x*4*(1-l)^3
        x = (L'(0)-1)/3

        2*f(h)-1 = (L'-1)/3
        f(h) = (L'-1)/6+0.5
    f(h) <= 0.5
        x = (f(h) - 0.5) * 1.9
        L = l * (1+x)
        x = L/l-1
        f(h) = (L/l-1)/1.9+0.5

Hue Curve
    H = (f(h)-0.5)*2+h
    f(h) = (H-h)/2+0.5

Saturation Curve
    f(h) > 0.5:
        p = (f(h)-0.5)*2
        S = (1 - p) * s + p * 2s
        S/s = (1 - p) + 2p
        S/s = 1+p
        p = S/s-1
        (f(h)-0.5)*2 = S/s-1
        2f(h)-1 = S/s-1
        f(h) = S/s*0.5
    f(h) < 0.5:
        S = s*(1+2*(f(h)-0.5))
        f(h) = S/s*0.5

Value Curve
    f(h) > 0.5:
        p = f(h)-0.5
        V = (1-p)*v + p*2v
        V/v = 1+p
        V/v = 1+f(h)-0.5
        f(h) = V/v-0.5
    f(h) < 0.5:
        V = v * (1+f(h)-0.5)
        V = v*(0.5+f(h))
        f(h) = V/v-0.5

Skin tonal range reference:
https://skintone.google/

skin tone range [45, 85]
"""

import bisect
from collections.abc import Callable, Mapping
from typing import Sequence

from profile_generator.main.profile_params import (
    Hsv,
    HsvValue,
    ProfileParams,
)
from profile_generator.model.color import lab
from profile_generator.model.view import raw_therapee
from profile_generator.unit import Vector
from profile_generator.unit.line import Line
from profile_generator.unit.point import Point
from profile_generator.unit.precision import equals

_SKIN_TONE_LAB_HUE_RANGE = (45, 85)


def generate(profile_params: ProfileParams, exclude_default: bool) -> Mapping[str, str]:
    hsv = profile_params.colors.grading.hsv
    if exclude_default and not hsv.is_set:
        return {}

    hue = get_adjustments(hsv, _convert_to_hue)
    saturation = get_adjustments(hsv, _convert_to_saturation)
    value = get_adjustments(hsv, _convert_to_value)
    is_enabled = any(len(eq) > 0 for eq in (hue, saturation, value))
    return {
        "HSVEnabled": str(is_enabled).lower(),
        "HSVHCurve": (raw_therapee.present_linear_equalizer(hue)),
        "HSVSCurve": (raw_therapee.present_linear_equalizer(saturation)),
        "HSVVCurve": (raw_therapee.present_linear_equalizer(value)),
    }


def get_adjustments(
    hsv: Hsv,
    convert: Callable[[HsvValue], float],
) -> Sequence[Point]:
    adjustments = [
        (hue, convert(adjustment))
        for hue, adjustment in (
            (0.0, hsv.red),
            (30.0 / 360.0, hsv.orange),
            (60.0 / 360.0, hsv.yellow),
            (120.0 / 360.0, hsv.green),
            (180.0 / 360.0, hsv.cyan),
            (240.0 / 360.0, hsv.blue),
            (300.0 / 360.0, hsv.magenta),
        )
    ]
    return _make_lch_equalizer(adjustments)
    # return sorted([Point(lab.to_rgb_hue(x), y) for x, y in equalizer])


def _get_hue(color: Vector) -> float:
    return lab.to_lch(color)[2]


def _convert_to_hue(hsv: HsvValue) -> float:
    """
    -30..+30
    """
    return hsv.hue.value / 2 + 0.5


def _convert_to_saturation(hsv: HsvValue) -> float:
    """
    0..2
    """
    return hsv.saturation.value / 2


def _convert_to_value(hsv: HsvValue) -> float:
    """
    0,5..1,5
    """
    return hsv.value.value - 0.5


def _convert_to_luminance(value: float) -> float:
    scale = 1 + value / 10 * 0.5
    if scale > 1:
        return (scale - 1) / 6 + 0.5
    else:
        return (scale - 1) / 1.9 + 0.5


def _convert_to_chroma(value: float) -> float:
    scale = 1 + value / 10
    return (scale - 1) / 2 + 0.5


def _convert_to_lch_hue(value: float) -> float:
    difference = value * 3
    return (difference / 180 * 3.14159) / 1.7 + 0.5


def _make_lch_equalizer(adjustments: list[tuple[float, float]]) -> list[Point]:
    equalizer = [Point(x, y) for x, y in adjustments]

    if all((equals(y, 0.5) for _, y in equalizer)):
        return []

    return equalizer


def _add_eq_point(equalizer: list[Point], x: float, protection: float) -> None:
    length = len(equalizer)
    i = bisect.bisect(equalizer, x, key=lambda point: point.x)
    line = Line.from_points(equalizer[(i - 1) % length], equalizer[i % length])
    equalizer.insert(i, Point(x, (1 - protection) * line.get_y(x) + protection * 0.5))
