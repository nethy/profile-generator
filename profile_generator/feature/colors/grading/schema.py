from profile_generator.main.profile_params import ColorToningChannel
from profile_generator.schema.object_schema import object_of
from profile_generator.schema.options_schema import options_of
from profile_generator.schema.range_schema import range_of
from profile_generator.schema.tuple_schema import tuple_of

_LCH_VALUE_SCHEMA = tuple_of(
    range_of(-10.0, 10.0),
    range_of(0.0, 20.0),
    range_of(0.0, 360.0),
)

_TONING_SCHEMA = object_of(
    {
        "channels": options_of(*[item.name for item in ColorToningChannel]),
        "black": _LCH_VALUE_SCHEMA,
        "shadow": _LCH_VALUE_SCHEMA,
        "midtone": _LCH_VALUE_SCHEMA,
        "highlight": _LCH_VALUE_SCHEMA,
        "white": _LCH_VALUE_SCHEMA,
    }
)

_HSV_VALUE_SCHEMA = tuple_of(
    range_of(-30.0, 30.0),
    range_of(0.0, 2.0),
    range_of(0.5, 1.5),
)

_HSV_SCHEMA = object_of(
    {
        "red": _HSV_VALUE_SCHEMA,
        "orange": _HSV_VALUE_SCHEMA,
        "yellow": _HSV_VALUE_SCHEMA,
        "green": _HSV_VALUE_SCHEMA,
        "cyan": _HSV_VALUE_SCHEMA,
        "blue": _HSV_VALUE_SCHEMA,
        "magenta": _HSV_VALUE_SCHEMA,
    }
)

SCHEMA = object_of(
    {"toning": _TONING_SCHEMA, "hsv": _HSV_SCHEMA, "matte": range_of(0.0, 10.0)}
)
