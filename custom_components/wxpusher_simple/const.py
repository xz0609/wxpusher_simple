from __future__ import annotations

DOMAIN = "wxpusher_simple"

BASE_URL = "https://wxpusher.zjiecode.com/api/send/message/simple-push"

CONF_SPT = "spt"
CONF_NAME = "name"

ATTR_CONTENT = "content"
ATTR_CONTENT_TYPE = "contentType"
ATTR_SUMMARY = "summary"
ATTR_URL = "url"

CONTENT_TYPE_TEXT = 1
CONTENT_TYPE_HTML = 2
CONTENT_TYPE_MARKDOWN = 3

DEFAULT_CONTENT_TYPE = CONTENT_TYPE_HTML
DEFAULT_NAME = "WxPusher"
