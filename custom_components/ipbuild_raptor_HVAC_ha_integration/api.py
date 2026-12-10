"""Client HTTP per l'API locale del gateway Madoka (/api/info, /api/entities, /api/status, /api/command)."""
from __future__ import annotations

import asyncio
from typing import Any

import aiohttp

from .const import REQUEST_TIMEOUT


class MadokaApiError(Exception):
    """Dispositivo non raggiungibile o risposta non valida."""


async def _get_json(session: aiohttp.ClientSession, host: str, path: str) -> dict[str, Any]:
    url = f"http://{host}{path}"
    try:
        async with asyncio.timeout(REQUEST_TIMEOUT):
            async with session.get(url) as resp:
                resp.raise_for_status()
                data = await resp.json(content_type=None)
    except (aiohttp.ClientError, TimeoutError, ValueError) as err:
        raise MadokaApiError(f"{url}: {err}") from err

    if not isinstance(data, dict):
        raise MadokaApiError(f"{url}: risposta inattesa")
    return data


async def async_get_info(session: aiohttp.ClientSession, host: str) -> dict[str, Any]:
    return await _get_json(session, host, "/api/info")


async def async_get_status(session: aiohttp.ClientSession, host: str) -> dict[str, Any]:
    return await _get_json(session, host, "/api/status")


async def async_get_entities(session: aiohttp.ClientSession, host: str) -> dict[str, Any]:
    """Elenco delle entita' del firmware (stesse della discovery MQTT)."""
    return await _get_json(session, host, "/api/entities")


async def async_post_command(
    session: aiohttp.ClientSession, host: str, payload: dict[str, Any]
) -> None:
    """Mette in coda un comando sul gateway (risposta {"status":"queued"}).

    Comando generico:  {"entity": "<id>", "value": ...}
    Chiavi storiche:   {"mode": "cool"} / {"fan_mode": "low"} / {"temperature": 22} ...
    Il gateway accetta un solo comando per richiesta.
    """
    url = f"http://{host}/api/command"
    try:
        async with asyncio.timeout(REQUEST_TIMEOUT):
            async with session.post(url, json=payload) as resp:
                resp.raise_for_status()
                await resp.read()
    except (aiohttp.ClientError, TimeoutError) as err:
        raise MadokaApiError(f"{url}: {err}") from err
