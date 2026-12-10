"""Scheda climate del Madoka: modalita', temperatura target, ventola, accensione."""
from __future__ import annotations

from typing import Any

from homeassistant.components.climate import (
    ATTR_HVAC_MODE,
    ClimateEntity,
    ClimateEntityFeature,
    HVACMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, FAN_MODE_KEY
from .entity import MadokaEntity

# Stessi valori della discovery MQTT del firmware (climate_fill in ha_discovery.c)
HVAC_MODES = [
    HVACMode.OFF,
    HVACMode.AUTO,
    HVACMode.COOL,
    HVACMode.HEAT,
    HVACMode.DRY,
    HVACMode.FAN_ONLY,
]
FAN_MODES = ["auto", "low", "medium", "high"]
MIN_TEMP = 16
MAX_TEMP = 32


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        MadokaClimate(coordinator, desc)
        for desc in coordinator.entities
        if desc.get("platform") == "climate"
    )


def _to_float(raw: str | None) -> float | None:
    if raw is None:
        return None
    try:
        return float(raw)
    except ValueError:
        return None


class MadokaClimate(MadokaEntity, ClimateEntity):
    _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_hvac_modes = HVAC_MODES
    _attr_fan_modes = FAN_MODES
    _attr_min_temp = MIN_TEMP
    _attr_max_temp = MAX_TEMP
    _attr_target_temperature_step = 1
    _attr_supported_features = (
        ClimateEntityFeature.TARGET_TEMPERATURE
        | ClimateEntityFeature.FAN_MODE
        | ClimateEntityFeature.TURN_ON
        | ClimateEntityFeature.TURN_OFF
    )

    def __init__(self, coordinator, desc: dict[str, Any]) -> None:
        super().__init__(coordinator, desc)
        self._attr_name = None             # la scheda principale prende il nome del dispositivo

    # --- stato ---
    @property
    def hvac_mode(self) -> HVACMode | None:
        # il firmware pubblica "off" se spento, altrimenti la modalita' HA corrente
        raw = self.coordinator.value("CLIMATE")
        if raw is None:
            return None
        try:
            return HVACMode(raw)
        except ValueError:
            return None

    @property
    def current_temperature(self) -> float | None:
        return _to_float(self.coordinator.value("TEMP_INT"))

    @property
    def target_temperature(self) -> float | None:
        # come state/target_temperature del firmware: in riscaldamento il setpoint caldo,
        # altrimenti quello di raffrescamento
        key = "SP_HEAT" if self.hvac_mode == HVACMode.HEAT else "SP_COOL"
        return _to_float(self.coordinator.value(key))

    @property
    def fan_mode(self) -> str | None:
        return self.coordinator.value(FAN_MODE_KEY)

    # --- comandi ---
    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        if hvac_mode == HVACMode.OFF:
            await self.coordinator.async_send_command(
                {"mode": "off"}, {"CLIMATE": "off", "POWER": "OFF"}
            )
            return

        # da spento prima si accende, poi si imposta la modalita'
        if self.hvac_mode in (None, HVACMode.OFF):
            await self.coordinator.async_send_command(
                {"entity": "POWER", "value": "ON"}, {"POWER": "ON"}
            )
        await self.coordinator.async_send_command(
            {"mode": hvac_mode.value}, {"CLIMATE": hvac_mode.value, "POWER": "ON"}
        )

    async def async_set_temperature(self, **kwargs: Any) -> None:
        if (mode := kwargs.get(ATTR_HVAC_MODE)) is not None:
            await self.async_set_hvac_mode(HVACMode(mode))
        if (temp := kwargs.get(ATTR_TEMPERATURE)) is None:
            return

        # il firmware scrive il setpoint caldo in HEAT, entrambi in AUTO, quello freddo altrimenti
        shown = f"{float(temp):.1f}"
        mode = self.hvac_mode
        if mode == HVACMode.HEAT:
            optimistic = {"SP_HEAT": shown}
        elif mode == HVACMode.AUTO:
            optimistic = {"SP_COOL": shown, "SP_HEAT": shown}
        elif mode in (None, HVACMode.OFF):
            optimistic = None      # da spento non si sa quale setpoint scrive il Madoka
        else:
            optimistic = {"SP_COOL": shown}
        await self.coordinator.async_send_command({"temperature": temp}, optimistic)

    async def async_set_fan_mode(self, fan_mode: str) -> None:
        await self.coordinator.async_send_command(
            {"fan_mode": fan_mode}, {FAN_MODE_KEY: fan_mode}
        )

    async def async_turn_on(self) -> None:
        await self.coordinator.async_send_command(
            {"entity": "POWER", "value": "ON"}, {"POWER": "ON"}
        )

    async def async_turn_off(self) -> None:
        await self.async_set_hvac_mode(HVACMode.OFF)
