from unittest import TestCase

from profile_generator.main.profile_params import ProfileParams

from .profile_generator import generate


class ProfileGeneratorTest(TestCase):
    def test_generate_defaults(self) -> None:
        self.assertEqual(
            generate(ProfileParams(), False),
            {
                "WaveletEnabled": "false",
                "WaveletContrast1": "0",
                "WaveletContrast2": "0",
                "WaveletContrast3": "0",
                "WaveletContrast4": "0",
                "WaveletContrast5": "0",
            },
        )

    def test_generate_local_contrast(self) -> None:
        profile_params = ProfileParams()
        profile_params.parse({"tone": {"curve": {"sigmoid": {"slope": 1.4}}}})
        self.assertEqual(
            generate(profile_params, False),
            {
                "WaveletEnabled": "true",
                "WaveletContrast1": "14",
                "WaveletContrast2": "29",
                "WaveletContrast3": "29",
                "WaveletContrast4": "29",
                "WaveletContrast5": "14",
            },
        )
