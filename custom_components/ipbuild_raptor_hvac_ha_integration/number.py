"""Number del firmware (LUMINOSITA' OCCHIO) con min/max/step da /api/entities."""
from __future__ import annotations

from typing import Any

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .entity import MadokaEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        MadokaNumber(coordinator, desc)
        for desc in coordinator.entities
        if desc.get("platform") == "number"
    )


class MadokaNumber(MadokaEntity, NumberEntity):
    _attr_mode = NumberMode.SLIDER

    def __init__(self, coordinator, desc: dict[str, Any]) -> None:
        super().__init__(coordinator, desc)
        self._attr_native_min_value = float(desc.get("min", 0))
        self._attr_native_max_value = float(desc.get("max", 100))
        self._attr_native_step = float(desc.get("step", 1)) or 1.0
        self._attr_native_unit_of_measurement = desc.get("unit")

    @property
    def native_value(self) -> float | None:
        raw = self._raw
        if raw is None:
            return None
        try:
            return float(raw)
        except ValueError:
            return None

    async def async_set_native_value(self, value: float) -> None:
        number: int | float = int(value) if float(value).is_integer() else value
        await self.coordinator.async_send_command(
            {"entity": self._ent_id, "value": number}, {self._ent_id: str(number)}
        )
