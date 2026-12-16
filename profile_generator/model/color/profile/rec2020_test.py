from profile_generator.model import linalg
from profile_generator.model.color import constants, xyz
from profile_generator.model.linalg_test import LinalgTestCase

from . import rec2020


class Rec2020Test(LinalgTestCase):
    def test_matrixes(self) -> None:
        matrix = xyz.conversion_matrix_of(
            rec2020.REC2020_XY, rec2020.REC2020.white_point
        )
        inverse = linalg.inverse(matrix)

        self.assert_matrix_equal(rec2020.REC2020.xyz_matrix, matrix, 21)
        self.assert_matrix_equal(rec2020.REC2020.xyz_inverse_matrix, inverse, 21)

    def test_gamma(self) -> None:
        for luminance in (i / 100 for i in range(101)):
            self.assertAlmostEqual(
                rec2020.inverse_gamma(rec2020.gamma(luminance)), luminance
            )

    def test_gamma_middle_grey(self) -> None:
        self.assertAlmostEqual(
            rec2020.gamma(constants.GREY18_LINEAR), 0.41413119918259894
        )
