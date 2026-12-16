from unittest import TestCase

from profile_generator.main.profile_params import ProfileParams

from .hsv import generate

DEFAULT = {
    "HSVEnabled": "false",
    "HSVHCurve": "0;",
    "HSVSCurve": "0;",
    "HSVVCurve": "0;",
}


class HsvTest(TestCase):
    def test_generate_default(self) -> None:
        params = ProfileParams()
        params.parse({})

        self.assertDictEqual(generate(params, False), DEFAULT)

    def test_generate_hue(self) -> None:
        params = ProfileParams()
        params.parse(
            {
                "colors": {
                    "grading": {
                        "hsv": {
                            "yellow": [6, 1, 1],
                            "blue": [-6, 1, 1],
                        }
                    }
                }
            }
        )

        self.assertDictEqual(
            generate(params, False),
            DEFAULT
            | {
                "HSVEnabled": "true",
                "HSVHCurve": "1;0.0000000;0.5000000;0.0000000;0.0000000;"
                + "0.0833333;0.5000000;0.0000000;0.0000000;"
                + "0.1666667;3.5000000;0.0000000;0.0000000;"
                + "0.3333333;0.5000000;0.0000000;0.0000000;"
                + "0.5000000;0.5000000;0.0000000;0.0000000;"
                + "0.6666667;-2.5000000;0.0000000;0.0000000;"
                + "0.8333333;0.5000000;0.0000000;0.0000000;",
            },
        )
