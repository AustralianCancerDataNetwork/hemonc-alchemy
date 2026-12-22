"""Sig rows whose unset required fields hold the source's not-specified placeholders."""

from hemonc_alchemy.model.entities import Sigs

SIG_PLACEHOLDERS = {
    "alldays": "NS",
    "cycle_length_lb": "NS",
    "cycle_length_ub": "NS",
    "cycle_length_unit": "NS",
    "doseminnum": "NS",
    "dosemaxnum": "NS",
    "doseunit": "NS",
    "frequency": "NS",
    "route": "NS",
    "subcomponent": "-",
}


def make_sig(**values) -> Sigs:
    """A `Sigs` row; fields the test leaves unset get the source placeholder."""
    return Sigs(**(SIG_PLACEHOLDERS | values))
