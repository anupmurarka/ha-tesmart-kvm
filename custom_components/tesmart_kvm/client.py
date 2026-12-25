"""Async TCP client for TESmart HDMI KVM switches (short-lived sockets)."""

from __future__ import annotations

import asyncio
from contextlib import suppress

from .const import (
    CMD_AUTO_DETECT,
    CMD_BUZZER,
    CMD_LED_TIMEOUT,
    CMD_QUERY_INPUT,
    CMD_STATUS_INPUT,
    CMD_SWITCH_INPUT,
    DEFAULT_TIMEOUT_SECONDS,
    FRAME_END,
    FRAME_HEADER,
)


class TesmartError(Exception):
    """Base error for TESmart KVM communication."""


class TesmartConnectionError(TesmartError):
    """Raised when the switch cannot be reached."""


class TesmartProtocolError(TesmartError):
    """Raised when the switch returns an unexpected response."""


def build_frame(command: int, value: int) -> bytes:
    """Build a 6-byte TESmart command frame."""
    return FRAME_HEADER + bytes((command & 0xFF, value & 0xFF, FRAME_END))


def parse_active_input(frame: bytes, input_count: int = 8) -> int:
    """Parse a 6-byte status response (`AA BB 03 11 <0idx> <chk>`) into 1-based port."""
    if len(frame) < 6:
        raise TesmartProtocolError(f"Short status frame: {frame.hex()}")
    if frame[:3] != FRAME_HEADER or frame[3] != CMD_STATUS_INPUT:
        raise TesmartProtocolError(f"Unexpected status frame: {frame.hex()}")
    port = frame[4] + 1
    if not 1 <= port <= input_count:
        raise TesmartProtocolError(f"Out-of-range input {port} in frame: {frame.hex()}")
    return port


class TesmartClient:
    """Stateless short-lived TCP client for TESmart KVM switches."""

    def __init__(
        self,
        host: str,
        port: int = 5000,
        input_count: int = 8,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
    ) -> None:
        self.host = host
        self.port = port
        self.input_count = input_count
        self.timeout = timeout
        self._lock = asyncio.Lock()

    async def _send(self, frame: bytes, expect_reply: bool = False) -> bytes:
        """Open a fresh TCP connection, send one frame, optionally read reply, and close."""
        async with self._lock:
            writer: asyncio.StreamWriter | None = None
            try:
                reader, writer = await asyncio.wait_for(
                    asyncio.open_connection(self.host, self.port),
                    timeout=self.timeout,
                )
                writer.write(frame)
                await asyncio.wait_for(writer.drain(), timeout=self.timeout)
                if not expect_reply:
                    return b""
                data = await asyncio.wait_for(reader.read(64), timeout=self.timeout)
                return data
            except (OSError, TimeoutError) as err:
                raise TesmartConnectionError(
                    f"Failed communicating with TESmart KVM at {self.host}:{self.port}: {err}"
                ) from err
            finally:
                if writer is not None:
                    writer.close()
                    with suppress(Exception):
                        await writer.wait_closed()

    async def async_get_active_input(self) -> int:
        """Query the currently active input (1-based)."""
        reply = await self._send(build_frame(CMD_QUERY_INPUT, 0x00), expect_reply=True)
        return parse_active_input(reply, self.input_count)

    async def async_select_input(self, input_number: int) -> None:
        """Switch to the specified 1-based input port."""
        if not 1 <= input_number <= self.input_count:
            raise ValueError(f"Input number must be 1..{self.input_count}, got {input_number}")
        await self._send(build_frame(CMD_SWITCH_INPUT, input_number))

    async def async_set_buzzer(self, enabled: bool) -> None:
        """Enable (unmute) or disable (mute) the front-panel buzzer."""
        await self._send(build_frame(CMD_BUZZER, 0x01 if enabled else 0x00))

    async def async_set_led_timeout(self, value_code: int) -> None:
        """Set the front-panel LED display timeout code (0x0A, 0x1E, or 0x00)."""
        await self._send(build_frame(CMD_LED_TIMEOUT, value_code))

    async def async_set_auto_detect(self, enabled: bool) -> None:
        """Enable or disable auto input detection."""
        await self._send(build_frame(CMD_AUTO_DETECT, 0x01 if enabled else 0x00))
