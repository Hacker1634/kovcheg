"""Restrictions and starter contents for the public gameplay preview."""
import os
import re
from contextvars import ContextVar

MESSAGE = "Бета-версия. Это действие пока недоступно."
CASINO_START = 10_000
GUEST_COOKIE = "kovcheg_beta"
TOKEN_CODE = "beta_token"
TOKEN_LIMIT = 1500
TOKEN_ICON = "/static/releases/winter-2026-r89/media/kovboxes/beta-token-still.webp"
TOKEN_DROP_MAX = 10
TOKEN_DROP_MINIMUMS = {
    "lootbox_winter-seasonal": 5,
    "lootbox_winter-ice": 5,
    "lootbox_seasonal": 4,
    "lootbox_epic": 3,
    "lootbox_rare": 2,
    "lootbox_common": 1,
}
PREVIEW_BOXES = tuple(TOKEN_DROP_MINIMUMS)
PREVIEW_PACKS = ("sweet_prize_skittles", "sweet_prize_milky_way", "sweet_prize_zerfer_marshmallow_duo")
PREVIEW_TREE_DECOR = (
    "tree_bauble_cube", "tree_star_north", "tree_garland_aurora",
    "tree_lights_gold", "tree_gifts_festive", "tree_snow_soft",
)
admin_entry = ContextVar("beta_admin_entry", default=False)

_GAME_WRITE = re.compile(
    r"/api/arcade/(?:courier/(?:start|progress|finish)|"
    r"(?:arena|ice|train|kovzone)/(?:rooms|join|leave|start|lobby|team|bots|ticket|flight))"
)
_FRIEND_WRITE = re.compile(
    r"/api/game/(?:invite|accept|decline|session/create|session/[0-9]+/(?:move|checkers-move|pong|rematch))"
)
_ALLOWED_POSTS = frozenset({
    "/api/chat/send", "/api/profile/tree/decorations",
    "/api/profile/skins/equip", "/api/profile/skins/unequip",
    "/api/profile/inventory/open-lootbox", "/api/profile/inventory/assemble-sweet-gift",
    "/api/arcade/casino/slots/spin", "/api/arcade/casino/start",
    "/api/arcade/roulette/spin", "/api/arcade/casino/settle",
    "/api/arcade/casino/vault/collect",
})


def deployed():
    return os.environ.get("KOVCHEG_BETA") == "1"


def enabled():
    return deployed() and not admin_entry.get()


def gameplay_write(path):
    return (
        path in _ALLOWED_POSTS
        or _GAME_WRITE.fullmatch(path) is not None
        or _FRIEND_WRITE.fullmatch(path) is not None
    )
