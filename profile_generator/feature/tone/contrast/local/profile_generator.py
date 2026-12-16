import math
from typing import Mapping

from profile_generator.main.profile_params import ProfileParams


def generate(profile_params: ProfileParams, exclude_default: bool) -> Mapping[str, str]:
    slope = profile_params.tone.curve.sigmoid.slope
    if exclude_default and not slope.is_set:
        return {}

    # contrast_level = round(100 * math.log(slope.value, 32))
    contrast_level_primary = 100 * (1 - (1 / math.pow(slope.value, 1.0)))
    contrast_level_secondary = round(contrast_level_primary / 2)
    contrast_level_primary = round(contrast_level_primary)
    is_enabled = contrast_level_primary > 0

    return {
        "WaveletEnabled": str(is_enabled).lower(),
        "WaveletContrast1": str(contrast_level_secondary),
        "WaveletContrast2": str(contrast_level_primary),
        "WaveletContrast3": str(contrast_level_primary),
        "WaveletContrast4": str(contrast_level_primary),
        "WaveletContrast5": str(contrast_level_secondary),
    }
