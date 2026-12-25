"""Constants for the TESmart HDMI KVM Switch integration."""

from __future__ import annotations

DOMAIN = "tesmart_kvm"

DEFAULT_NAME = "Theater KVM"
DEFAULT_PORT = 5000
DEFAULT_INPUT_COUNT = 8
DEFAULT_SCAN_INTERVAL_SECONDS = 15
DEFAULT_TIMEOUT_SECONDS = 2.0

CONF_INPUT_NAMES = "input_names"

# Protocol framing (HKS801-P23 / HKS1601-P23)
FRAME_HEADER = b"\xaa\xbb\x03"
FRAME_END = 0xEE

CMD_SWITCH_INPUT = 0x01
CMD_BUZZER = 0x02
CMD_LED_TIMEOUT = 0x03
CMD_QUERY_INPUT = 0x10
CMD_STATUS_INPUT = 0x11
CMD_AUTO_DETECT = 0x81

LED_TIMEOUT_OPTIONS: dict[str, int] = {
    "10s": 0x0A,
    "30s": 0x1E,
    "Never": 0x00,
}


def default_input_names(count: int = DEFAULT_INPUT_COUNT) -> list[str]:
    """Return default human-readable labels for inputs 1..count."""
    return [f"Input {idx}" for idx in range(1, count + 1)]
