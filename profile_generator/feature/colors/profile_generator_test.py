from unittest import TestCase

from profile_generator.main.profile_params import ProfileParams

from .grading import profile_generator_test as grading_test
from .profile_generator import generate

_DEFAULT = {
    "CCCurve": "0;",
    **grading_test.DEFAULT,
}


class ProfileGeneratorTest(TestCase):
    def test_generate_defaults(self) -> None:
        self.assertEqual(generate(ProfileParams(), False), _DEFAULT)

    def test_generate_vibrance(self) -> None:
        profile_params = ProfileParams()
        profile_params.parse({"colors": {"vibrance": 5}})

        self.assertEqual(
            generate(profile_params, False),
            _DEFAULT
            | {
                "CCCurve": "4;0.0000000;0.0000000;0.0274510;0.0402718;"
                + "0.0549020;0.0788718;0.0862745;0.1211737;"
                + "0.1176471;0.1617647;0.1490196;0.2008421;"
                + "0.1803922;0.2385742;0.2117647;0.2751050;"
                + "0.2431373;0.3105589;0.2784314;0.3492908;"
                + "0.3137255;0.3869281;0.3490196;0.4235849;"
                + "0.3843137;0.4593601;0.4196078;0.4943394;"
                + "0.4549020;0.5285982;0.4901961;0.5622023;"
                + "0.5254902;0.5952098;0.5607843;0.6276723;"
                + "0.5960784;0.6596354;0.6313725;0.6911399;"
                + "0.6666667;0.7222222;0.7058824;0.7563025;"
                + "0.7450980;0.7899419;0.7843137;0.8231761;"
                + "0.8235294;0.8560372;0.8627451;0.8885537;"
                + "0.9019608;0.9207516;0.9411765;0.9526542;"
                + "0.9803922;0.9842826;1.0000000;1.0000000;",
            },
        )
