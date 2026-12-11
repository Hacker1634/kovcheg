"""Gameplay preview. Economy writes stay closed for the whole deployment."""
import os
import re
from contextvars import ContextVar

MESSAGE = "Бета-версия. Это действие пока недоступно."
CASINO_START = 10_000
PREVIEW_BOXES = ("lootbox_winter-ice", "lootbox_winter-seasonal")
PREVIEW_TREE_DECOR = frozenset({"tree_box_bronze", "tree_star_north", "tree_bauble_k"})
admin_entry = ContextVar("beta_admin_entry", default=False)

_GAME_WRITE = re.compile(
    r"/api/arcade/(?:courier/(?:start|progress|finish)|"
    r"(?:arena|ice|train|kovzone)/(?:rooms|join|leave|start|lobby|team|bots|ticket|flight))"
)
_FRIEND_WRITE = re.compile(
    r"/api/game/(?:invite|accept|decline|session/create|session/[0-9]+/(?:move|checkers-move|pong|rematch))"
)
_CASINO_WRITE = frozenset({
    "/api/arcade/casino/slots/spin", "/api/arcade/casino/start",
    "/api/arcade/roulette/spin", "/api/arcade/casino/settle",
    "/api/arcade/casino/vault/collect",
})


def enabled():
    return os.environ.get("KOVCHEG_BETA") == "1"


def gameplay_write(path):
    return (
        path in {"/api/chat/send", "/api/profile/tree/decorations"}
        or path in _CASINO_WRITE
        or _GAME_WRITE.fullmatch(path) is not None
        or _FRIEND_WRITE.fullmatch(path) is not None
    )


def admin_config_write(path):
    return not (
        re.fullmatch(r"/api/admin/users/[0-9]+/(?:balance|inventory(?:/[0-9]+)?|login-gifts)", path)
        or re.fullmatch(r"/api/admin/tasks/user/[0-9]+/approve", path)
        or re.fullmatch(r"/api/admin/shop/item-claim-requests/[0-9]+/fulfill", path)
    )
