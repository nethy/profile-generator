from unittest import TestCase

from profile_generator.model.color import constants
from profile_generator.model.color.profile import SRGB

from .tone_curve import get_rgb_contrast, get_rgb_flat

_GREY_18 = 0.1


class TestToneCurve(TestCase):
    def test_srgb_flat(self) -> None:
        curve = get_rgb_flat(_GREY_18)

        self.assertAlmostEqual(curve(0), 0)
        self.assertAlmostEqual(curve(1), 1)
        self.assertAlmostEqual(curve(SRGB.gamma(_GREY_18)), 0.4416899)
        self.assertAlmostEqual(curve(0.2), 0.2682789)
        self.assertAlmostEqual(curve(0.8), 0.8538593)

    def test_srgb_contrast(self) -> None:
        curve = get_rgb_contrast(2)

        self.assertAlmostEqual(curve(0), 0)
        self.assertAlmostEqual(curve(1), 1)
        self.assertAlmostEqual(curve(constants.GREY18_SRGB), constants.GREY18_SRGB)
        self.assertAlmostEqual(curve(0.2), 0.0564814)
        self.assertAlmostEqual(curve(0.8), 0.9306251)
