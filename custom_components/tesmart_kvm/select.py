"""Select entities for TESmart HDMI KVM Switch."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import TesmartConfigEntry
from .const import (
    CONF_INPUT_NAMES,
    DEFAULT_INPUT_COUNT,
    DOMAIN,
    LED_TIMEOUT_OPTIONS,
    default_input_names,
)
from .coordinator import TesmartCoordinator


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
    """Set up select entities for TESmart KVM."""
    runtime = entry.runtime_data
    input_names = list(entry.options.get(CONF_INPUT_NAMES, default_input_names()))
    while len(input_names) < DEFAULT_INPUT_COUNT:
        input_names.append(f"Input {len(input_names) + 1}")

    async_add_entities(
        [
            TesmartActiveInputSelect(entry, runtime.coordinator, input_names),
            TesmartLedTimeoutSelect(entry, runtime.coordinator),
        ]
    )


class TesmartActiveInputSelect(CoordinatorEntity[TesmartCoordinator], SelectEntity):
    """Select entity for the active HDMI input port (1..8)."""

    _attr_has_entity_name = True
    _attr_name = "Input"
    _attr_icon = "mdi:video-switch"

    def __init__(
        self,
        entry: TesmartConfigEntry,
        coordinator: TesmartCoordinator,
        input_names: list[str],
    ) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._input_names = input_names[:DEFAULT_INPUT_COUNT]
        self._attr_unique_id = f"{entry.entry_id}_input"
        self._attr_device_info = _device_info(entry)
        self._attr_options = list(self._input_names)

    @property
    def current_option(self) -> str | None:
        """Return the currently active input label."""
        port = self.coordinator.data
        if port is None or not 1 <= port <= len(self._input_names):
            return None
        return self._input_names[port - 1]

    async def async_select_option(self, option: str) -> None:
        """Switch the KVM to the chosen input port."""
        port = self._input_names.index(option) + 1
        await self.coordinator.client.async_select_input(port)
        self.coordinator.async_set_updated_data(port)


class TesmartLedTimeoutSelect(RestoreEntity, SelectEntity):
    """Select entity for front-panel LED display timeout (assumed state)."""

    _attr_has_entity_name = True
    _attr_name = "LED display timeout"
    _attr_icon = "mdi:led-on"
    _attr_assumed_state = True
    _attr_entity_category = EntityCategory.CONFIG
    _attr_options = list(LED_TIMEOUT_OPTIONS.keys())

    def __init__(
        self,
        entry: TesmartConfigEntry,
        coordinator: TesmartCoordinator,
    ) -> None:
        self._coordinator = coordinator
        self._attr_unique_id = f"{entry.entry_id}_led_timeout"
        self._attr_device_info = _device_info(entry)
        self._attr_current_option = None

    async def async_added_to_hass(self) -> None:
        """Restore last selected timeout across restarts."""
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last is not None and last.state in LED_TIMEOUT_OPTIONS:
            self._attr_current_option = last.state

    async def async_select_option(self, option: str) -> None:
        """Send LED timeout command to the switch."""
        code = LED_TIMEOUT_OPTIONS[option]
        await self._coordinator.client.async_set_led_timeout(code)
        self._attr_current_option = option
        self.async_write_ha_state()
