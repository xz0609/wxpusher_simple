from __future__ import annotations

import logging
from typing import Any

import aiohttp

from homeassistant.components.notify import (
    ATTR_DATA,
    ATTR_MESSAGE,
    ATTR_TITLE,
    NotifyEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    ATTR_CONTENT_TYPE,
    ATTR_SUMMARY,
    ATTR_URL,
    BASE_URL,
    CONF_NAME,
    CONF_SPT,
    DEFAULT_CONTENT_TYPE,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    spt = config_entry.data.get(CONF_SPT)
    name = config_entry.data.get(CONF_NAME)
    async_add_entities([WxPusherSimpleNotifyEntity(hass, spt, name, config_entry.entry_id)])


class WxPusherSimpleNotifyEntity(NotifyEntity):
    _attr_has_entity_name = True
    _attr_icon = "mdi:message-text"

    def __init__(
        self,
        hass: HomeAssistant,
        spt: str,
        name: str,
        entry_id: str,
    ) -> None:
        self.hass = hass
        self._spt = spt
        self._entry_id = entry_id
        self._attr_unique_id = f"{DOMAIN}_{entry_id}"
        self._attr_name = name
        self._session = async_get_clientsession(hass)

    async def async_send_message(self, message: str, **kwargs: Any) -> None:
        title = kwargs.get(ATTR_TITLE, "")
        data = kwargs.get(ATTR_DATA, {})

        content_type = data.get(ATTR_CONTENT_TYPE, DEFAULT_CONTENT_TYPE)
        url = data.get(ATTR_URL, "")
        summary = data.get(ATTR_SUMMARY, title)

        payload = {
            "content": message,
            "contentType": content_type,
            "spt": self._spt,
        }

        if summary:
            payload["summary"] = summary[:20]
        if url:
            payload["url"] = url

        try:
            async with self._session.post(
                BASE_URL,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=10),
            ) as response:
                result = await response.json()
                if result.get("code") != 1000:
                    error_msg = result.get("msg", "Unknown error")
                    _LOGGER.error("Failed to send WxPusher message: %s", error_msg)
                    raise HomeAssistantError(f"Failed to send message: {error_msg}")
                _LOGGER.debug("WxPusher message sent successfully")
        except aiohttp.ClientError as ex:
            _LOGGER.error("Error sending WxPusher message: %s", ex)
            raise HomeAssistantError(f"Network error: {ex}") from ex
        except HomeAssistantError:
            raise
        except Exception as ex:
            _LOGGER.error("Unexpected error sending WxPusher message: %s", ex)
            raise HomeAssistantError(f"Unexpected error: {ex}") from ex
