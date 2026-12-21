"""Coordinator: legge /api/status, tiene aggiornato l'elenco entita' e invia i comandi."""
from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import datetime, timedelta
from time import monotonic
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.core import CALLBACK_TYPE, HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import (
    MadokaApiError,
    async_get_entities,
    async_get_info,
    async_get_status,
    async_post_command,
)
from .const import (
    COMMAND_REFRESH_DELAY,
    CONF_CFG_REV,
    CONF_SERIAL,
    DEFAULT_SCAN_INTERVAL,
    DEVICE_HW_VERSION,
    DEVICE_MANUFACTURER,
    DEVICE_MODEL,
    DEVICE_NAME,
    DOMAIN,
    FAN_MODE_KEY,
    MSG_COMMAND_FAILED,
    PENDING_TTL,
    SERIAL_PREFIX,
)

_LOGGER = logging.getLogger(__name__)


class MadokaCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Aggiorna lo stato del Madoka, rileva il cambio di cfg_rev e invia i comandi."""

    config_entry: ConfigEntry

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            config_entry=entry,
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )
        self.info: dict[str, Any] = {}
        # descrittori delle entita' (id, nome, piattaforma, unita', categoria, abilitata...)
        self.entities: list[dict[str, Any]] = []
        self._entities_rev: int | None = None
        self._reload_scheduled = False
        self._fw: str | None = None
        self.watch_rev = False   # attivato da __init__ dopo il primo setup

        # valori richiesti con un comando e non ancora confermati dal firmware: id -> (valore, scadenza)
        self._pending: dict[str, tuple[str, float]] = {}
        self._cancel_refresh: CALLBACK_TYPE | None = None

    # --- valori letti dal firmware (come le entita' MQTT omonime) ---
    def value(self, ent_id: str) -> str | None:
        return ((self.data or {}).get("entities") or {}).get(ent_id)

    # coordinator.py
    def device_info(self) -> DeviceInfo:
        serial = self.config_entry.data[CONF_SERIAL]  # "MADOKA_10BDA3CBE2AC"
        fw = (self.info or {}).get("fw")  # "26.1.2"
        return DeviceInfo(
            identifiers={(DOMAIN, serial)},  # NON cambiare
            name=DEVICE_NAME,
            manufacturer=DEVICE_MANUFACTURER,
            model=DEVICE_MODEL,
            sw_version=f"v{fw}" if fw else None,
            hw_version=DEVICE_HW_VERSION,
            serial_number=serial.removeprefix(SERIAL_PREFIX),
        )

    # --- aggiornamento ---
    async def _async_update_data(self) -> dict[str, Any]:
        session = async_get_clientsession(self.hass)
        host = self.config_entry.data[CONF_HOST]

        try:
            self.info = await async_get_info(session, host)
            new_rev = self.info.get("cfg_rev", 0)

            # l'elenco entita' si rilegge al primo giro e a ogni cambio di cfg_rev
            if not self.entities or new_rev != self._entities_rev:
                desc = await async_get_entities(session, host)
                self.entities = desc.get("entities", [])
                self._entities_rev = new_rev

            status = await async_get_status(session, host)
        except MadokaApiError as err:
            raise UpdateFailed(str(err)) from err

        # Il firmware e' stato aggiornato con ENT_CFG_REV nuovo: serve ricreare le entita'
        if (
            self.watch_rev
            and new_rev != self.config_entry.data.get(CONF_CFG_REV)
            and not self._reload_scheduled
        ):
            self._reload_scheduled = True
            _LOGGER.warning(
                "cfg_rev cambiato (%s -> %s): ricreo le entita'",
                self.config_entry.data.get(CONF_CFG_REV),
                new_rev,
            )
            self.hass.async_create_task(
                self.hass.config_entries.async_reload(self.config_entry.entry_id)
            )

        values = dict(status.get("entities") or {})
        if fan := status.get("fan_mode_text"):
            values[FAN_MODE_KEY] = str(fan)
        status["entities"] = self._apply_pending(values)

        self._sync_device_registry()
        return status

    def _apply_pending(self, values: dict[str, str]) -> dict[str, str]:
        """Tiene il valore richiesto finche' il firmware non lo conferma (o scade)."""
        now = monotonic()
        for key, (wanted, expires) in list(self._pending.items()):
            if values.get(key) == wanted or now > expires:
                del self._pending[key]
            else:
                values[key] = wanted
        return values

    def _sync_device_registry(self) -> None:
        """La versione firmware del gateway puo' cambiare dopo un OTA: aggiorna il dispositivo."""
        fw = self.info.get("fw")
        if fw == self._fw:
            return
        first = self._fw is None
        self._fw = fw
        if first:
            return      # le entita' nascono gia' con questo valore (DeviceInfo)

        registry = dr.async_get(self.hass)
        device = registry.async_get_device(
            identifiers={(DOMAIN, self.config_entry.data[CONF_SERIAL])}
        )
        if device is not None:
            registry.async_update_device(device.id, sw_version=fw)

    # --- comandi ---
    async def async_send_command(
        self, payload: dict[str, Any], optimistic: dict[str, str] | None = None
    ) -> None:
        """Invia un comando al gateway e mostra subito il valore richiesto.

        `optimistic` = { id entita': valore }, nello stesso formato di /api/status.
        """
        session = async_get_clientsession(self.hass)
        host = self.config_entry.data[CONF_HOST]
        try:
            await async_post_command(session, host, payload)
        except MadokaApiError as err:
            raise HomeAssistantError(MSG_COMMAND_FAILED.format(err=err)) from err

        if optimistic:
            expires = monotonic() + PENDING_TTL
            for key, wanted in optimistic.items():
                self._pending[key] = (wanted, expires)
            if self.data is not None:
                self.async_set_updated_data(
                    {
                        **self.data,
                        "entities": {**(self.data.get("entities") or {}), **optimistic},
                    }
                )
        self._schedule_refresh()

    def _schedule_refresh(self) -> None:
        if self._cancel_refresh is not None:
            self._cancel_refresh()
        self._cancel_refresh = async_call_later(
            self.hass, COMMAND_REFRESH_DELAY, self._delayed_refresh
        )

    async def _delayed_refresh(self, _now: datetime) -> None:
        self._cancel_refresh = None
        await self.async_request_refresh()

    async def async_shutdown(self) -> None:
        if self._cancel_refresh is not None:
            self._cancel_refresh()
            self._cancel_refresh = None
        await super().async_shutdown()
