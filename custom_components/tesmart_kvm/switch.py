"""Switch entities for TESmart HDMI KVM Switch settings."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import STATE_ON, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from . import TesmartConfigEntry
from .client import TesmartClient
from .const import DOMAIN


def _device_info(entry: TesmartConfigEntry) -> DeviceInfo:
    return DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id)},
        name=entry.title,
        manufacturer="TESmart",
        model="HDMI KVM Switch (HKS801-P23)",
    )


async def async_setup_entry(
    hass: HomeAssistant,
    entry: TesmartConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up configuration switches for TESmart KVM."""
    client = entry.runtime_data.client
    async_add_entities(
        [
            TesmartSettingSwitch(
                entry=entry,
                key="buzzer",
                name="Buzzer",
                icon="mdi:volume-high",
                setter=client.async_set_buzzer,
            ),
            TesmartSettingSwitch(
                entry=entry,
                key="auto_detect",
                name="Auto input detect",
                icon="mdi:auto-fix",
                setter=client.async_set_auto_detect,
            ),
        ]
    )


class TesmartSettingSwitch(RestoreEntity, SwitchEntity):
    """Assumed-state configuration switch persisted via RestoreEntity."""

    _attr_has_entity_name = True
    _attr_assumed_state = True
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self,
        entry: TesmartConfigEntry,
        key: str,
        name: str,
        icon: str,
        setter: Callable[[bool], Awaitable[None]],
    ) -> None:
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_name = name
        self._attr_icon = icon
        self._attr_device_info = _device_info(entry)
        self._attr_is_on: bool | None = None
        self._setter = setter

    async def async_added_to_hass(self) -> None:
        """Restore last state across HA restarts."""
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last is not None and last.state in (STATE_ON, "off"):
            self._attr_is_on = last.state == STATE_ON

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn setting on."""
        await self._setter(True)
        self._attr_is_on = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn setting off."""
        await self._setter(False)
        self._attr_is_on = False
        self.async_write_ha_state()
