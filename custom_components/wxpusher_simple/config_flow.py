from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult

from .const import CONF_NAME, CONF_SPT, DEFAULT_NAME, DOMAIN

SPT_QR_URL = "https://wxpusher.zjiecode.com/api/qrcode/RwjGLMOPTYp35zSYQr0HxbCPrV9eU0wKVBXU1D5VVtya0cQXEJWPjqBdW3gKLifS.jpg"


class WxPusherSimpleFlowHandler(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1
    MINOR_VERSION = 1

    def __init__(self) -> None:
        self._spt: str | None = None

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            spt = user_input.get(CONF_SPT, "").strip()
            name = user_input.get(CONF_NAME, "").strip() or DEFAULT_NAME

            if not spt:
                errors["base"] = "no_spt"
            elif not spt.startswith("SPT_"):
                errors["base"] = "invalid_spt"
            else:
                await self.async_set_unique_id(spt)
                self._abort_if_unique_id_configured()

                return self.async_create_entry(
                    title=name,
                    data={CONF_SPT: spt, CONF_NAME: name},
                )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_SPT): str,
                    vol.Optional(CONF_NAME, default=DEFAULT_NAME): str,
                }
            ),
            errors=errors,
            description_placeholders={"spt_url": SPT_QR_URL},
        )

    async def async_step_reauth(
        self, entry_data: dict[str, Any]
    ) -> FlowResult:
        self._spt = entry_data.get(CONF_SPT)
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            spt = user_input.get(CONF_SPT, "").strip()

            if not spt:
                errors["base"] = "no_spt"
            elif not spt.startswith("SPT_"):
                errors["base"] = "invalid_spt"
            else:
                existing_entry = await self.async_set_unique_id(spt)
                if existing_entry:
                    self.hass.config_entries.async_update_entry(
                        existing_entry,
                        data={**existing_entry.data, CONF_SPT: spt},
                    )
                    await self.hass.config_entries.async_reload(existing_entry.entry_id)
                    return self.async_abort(reason="reauth_successful")

                errors["base"] = "unknown"

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_SPT, default=self._spt or ""): str,
                }
            ),
            errors=errors,
            description_placeholders={"spt_url": SPT_QR_URL},
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> WxPusherSimpleOptionsFlowHandler:
        return WxPusherSimpleOptionsFlowHandler(config_entry)


class WxPusherSimpleOptionsFlowHandler(config_entries.OptionsFlowWithConfigEntry):
    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            spt = user_input.get(CONF_SPT, "").strip()
            name = user_input.get(CONF_NAME, "").strip() or DEFAULT_NAME

            if not spt:
                errors["base"] = "no_spt"
            elif not spt.startswith("SPT_"):
                errors["base"] = "invalid_spt"
            else:
                new_data = {CONF_SPT: spt, CONF_NAME: name}
                self.hass.config_entries.async_update_entry(
                    self.config_entry,
                    title=name,
                    data=new_data,
                )
                return self.async_create_entry(title="", data={})

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_SPT, default=self.config_entry.data.get(CONF_SPT, "")
                    ): str,
                    vol.Optional(
                        CONF_NAME,
                        default=self.config_entry.data.get(CONF_NAME, DEFAULT_NAME),
                    ): str,
                }
            ),
            errors=errors,
            description_placeholders={"spt_url": SPT_QR_URL},
        )
