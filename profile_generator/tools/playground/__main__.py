# mypy: ignore-errors
# pylint: skip-file

import json
import math
import os
from array import array
from email.mime import base
from functools import partial
from itertools import starmap
from operator import itemgetter

import matplotlib.pyplot as plt
from PIL import Image

from profile_generator.feature.tone.contrast.sigmoid import contrast_sigmoid
from profile_generator.feature.tone.contrast.sigmoid.contrast_sigmoid_test import (
    _GREY18,
    _SLOPE,
)
from profile_generator.model import (
    bezier,
    color_chart,
    gamma,
    linalg,
    sigmoid,
    spline,
    tone_curve,
)
from profile_generator.model.color import constants, ergb, lab, rgb, xyz
from profile_generator.model.color.illuminant import D50_XYZ, D65_XYZ
from profile_generator.model.color.profile import SRGB
from profile_generator.model.color.profile.color_profile import ColorProfile
from profile_generator.model.color.profile.prophoto import PROPHOTO
from profile_generator.model.color.profile.rec2020 import REC2020, REC2020_XY
from profile_generator.model.color_chart import ColorChartLab
from profile_generator.model.view import raw_therapee
from profile_generator.unit import Curve, Line, Point, Strength, curve
from profile_generator.util import limit, search


def normalize(point):
    diff = (point.y - point.x) * 0.5
    return Point(point.x - diff, point.y - diff)


def print_points(points):
    for x, y in points:
        print_point(x, y)


def print_point(x, y):
    print(f"{x:.7f} {y:.7f}")


def print_eq_points(points):
    shoulder = 1 / 6
    print("ControlPoints")
    for p in points:
        print(round(p.x, 6), round(p.y, 6))
        print(round(shoulder, 6), round(shoulder, 6))


def find_x(fn, y):
    return search.jump_search(0, 1, fn, y)


def fn_diff(a, b):
    return (
        sum((abs(a(i) - b(i)) for i in (0.5 + 0.5 * i / 255 for i in range(256)))) / 256
    )


def lch_to_hsv(lab_color):
    return rgb.to_hsv(xyz.to_rgb(lab.to_xyz(lab.from_lch(lab_color)), SRGB))


def lab_hue_to_rgb_hue(HH):
    hr = 0.0

    if HH >= 0 and HH < 0.6:
        hr = 0.11666 * HH + 0.93
    elif HH >= 0.6 and HH < 1.4:
        hr = 0.1125 * HH - 0.0675
    elif HH >= 1.4 and HH < 2:
        hr = 0.2666 * HH - 0.2833
    elif HH >= 2 and HH < 3.14159:
        hr = 0.1489 * HH - 0.04785
    elif HH >= -3.14159 and HH < -2.8:
        hr = 0.23419 * HH + 1.1557
    elif HH >= -2.8 and HH < -2.3:
        hr = 0.16 * HH + 0.948
    elif HH >= -2.3 and HH < -0.9:
        hr = 0.12143 * HH + 0.85928
    elif HH >= -0.9 and HH < -0.1:
        hr = 0.2125 * HH + 0.94125
    elif HH >= -0.1 and HH < 0:
        hr = 0.1 * HH + 0.93

    if hr < 0.0:
        hr += 1.0
    elif hr > 1.0:
        hr -= 1.0

    return hr


def to_radians(degree):
    return round(math.radians(degree if degree < 180 else degree - 360), 5)


def lch_hue():
    shift = 6
    lab_hue = [(0, shift), (90, -shift), (180, shift), (270, -shift)]

    lab_hue_in_radians = starmap(
        lambda a, b: (to_radians(a), to_radians(a + b)), lab_hue
    )
    # print(list(lab_hue_in_radians))

    def as_equalizer(cur, new):
        return raw_therapee.EqPoint(lab_hue_to_rgb_hue(cur), (new - cur) / 1.7 + 0.5)

    equalizer_values = starmap(as_equalizer, lab_hue_in_radians)

    print_eq_points(sorted(list(equalizer_values), key=lambda eq_point: eq_point.x))


def lch_lightness():
    lab_lightness = [(45, 1.05), (225, 0.95)]

    lab_hue_in_radians = starmap(lambda a, b: (to_radians(a), b), lab_lightness)
    # print(list(lab_hue_in_radians))

    def as_equalizer(cur, new):
        result = 1
        if new > 1:
            result = (new - 1) / 6 + 0.5
        else:
            result = (new - 1) / 1.9 + 0.5
        return raw_therapee.EqPoint(lab_hue_to_rgb_hue(cur), result)

    equalizer_values = starmap(as_equalizer, lab_hue_in_radians)

    print_eq_points(sorted(list(equalizer_values), key=lambda eq_point: eq_point.x))


def display_fn(fn):
    xs, ys = zip(*curve.as_points(fn))

    plt.figure(figsize=(8, 8))
    plt.plot(xs, ys)
    plt.grid()
    plt.show()


def std_trc_mode(rgb, trc):
    return list(map(trc, rgb))


_EPS = 1e-7


def d65_to_d50(lin_rgb):
    return linalg.multiply_matrix_vector(
        REC2020.xyz_inverse_matrix, xyz.from_linear_rgb(lin_rgb, REC2020)
    )


def to_linear(g_rgb):
    return rgb.to_linear(g_rgb, REC2020)
    # return d65_to_d50(rgb.to_linear(g_rgb, REC2020))


def d50_to_d65(lin_rgb):
    d50_xyz = linalg.multiply_matrix_vector(REC2020.xyz_matrix, lin_rgb)
    return xyz.to_linear_rgb(d50_xyz, REC2020)


def to_encoded(lin_rgb):
    return rgb.from_linear(lin_rgb, REC2020)
    # return rgb.from_linear(d50_to_d65(lin_rgb), REC2020)


def magnitude(chr):
    return math.sqrt(sum((c * c for c in chr)))


def analyze_hue_preserved_curve(rec2020_rgb, trc):
    lin_rgb = to_linear(rec2020_rgb)
    l_in = rgb.linear_luminance(lin_rgb, REC2020)
    lin_chr = [c - l_in for c in lin_rgb]
    std_rgb = list(map(trc, lin_rgb))
    l_out = rgb.linear_luminance(std_rgb, REC2020)
    std_chr = [c - l_out for c in std_rgb]
    slope = abs(trc(l_in + _EPS) - trc(l_in - _EPS)) / (2.0 * _EPS)
    k_y = l_out / l_in
    # ratio = 0.5
    # k = math.pow(k_y, 1 - ratio) * math.pow(slope, ratio)
    k = magnitude(std_chr) / magnitude(lin_chr)
    out_chr = [k * c for c in lin_chr]
    out_rgb = [limit(l_out + c) for c in out_chr]
    g_rgb = to_encoded(out_rgb)

    mag_lin_chr = magnitude(lin_chr)
    mag_std_chr = magnitude(std_chr)

    print("l_in".ljust(7), l_in)
    print("l_lut".ljust(7), trc(l_in))
    print("l_out".ljust(7), l_out)
    print("lin_chr", lin_chr)
    print("std_chr", std_chr)
    # print("k_y".ljust(7), k_y)
    # print("slope".ljust(7), slope)
    print("k".ljust(7), k)
    print("out_chr", out_chr)
    print("out_rgb", out_rgb)
    print("g_rgb".ljust(7), g_rgb)
    print("std_rgb".ljust(7), to_encoded(list(map(trc, lin_rgb))))

    print(mag_lin_chr)
    print(mag_std_chr)


if __name__ == "__main__":
    # grey = SRGB.gamma(SRGB.inverse_gamma(87.975 / 255) / 2) * 255
    # print_points(contrast_sigmoid.get_tone_curve(106.845 / 255, 1.85))
    # print_points(contrast_sigmoid.get_tone_curve(87.30522037562211 / 255, 1))
    # print_points(contrast_sigmoid.flat(80.86382712430665 / 255))
    # print_points(contrast_sigmoid.get_tone_curve(80.86382712430665 / 255, 1.5))
    # print_points(contrast_sigmoid.get_tone_curve(63.189134638121 / 255, 2))

    # print_points(tone_curve._get_spline_flat(0.05))

    # contrast_curve = sigmoid.algebraic(math.pow(2, 0.25), math.sqrt(2))
    # print_points(
    #     midtone_pass(contrast_curve),
    # )

    # fn = spline.interpolate([(0, 0), (0.1, 0.09), (0.32, 0.43), (0.66, 0.87), (1, 1)])
    # linear_fn = lambda x: fn(SRGB.inverse_gamma(x))

    # target = SRGB.inverse_gamma(0.9)
    # print(target)
    # print(search.jump_search(0, 1, linear_fn, target))

    grey18_d40 = 0.136
    grey18_d7000 = 0.096
    grey18_g80 = 0.082
    grey18_g9 = 0.05
    slope = 1.6

    trc = tone_curve.get_linear(grey18_g80, slope)

    rec2020_yellow = [0.5686, 0.5255, 0.2353]
    rec2020_foliage = [0.2392, 0.2667, 0.1608]
    analyze_hue_preserved_curve(rec2020_yellow, trc)
