"""Archived inventory and catalog entries retained for historical records."""

from app.beta import TOKEN_CODE
from app.gift_fragments import RETIRED_FRAGMENT_ITEMS
from app.sweet_gifts import RETIRED_GIFT_PRIZES
from app.wardrobe import retired_character_item

ARCHIVED_ITEMS = frozenset((
    *RETIRED_FRAGMENT_ITEMS, *RETIRED_GIFT_PRIZES, "lootbox_legendary", "lootbox_mega", TOKEN_CODE,
))
ARCHIVED_CATEGORIES = frozenset(("сладости", "снеки", "шоколад", "артефакты", "тестовые"))


def hidden_inventory_item(item):
    if item is None or retired_character_item(item):
        return True
    code = (item.code or "").casefold()
    category = (item.category or "").strip().casefold()
    return (
        code in ARCHIVED_ITEMS
        or category in ARCHIVED_CATEGORIES
        or code.startswith(("test_", "qa_", "artifact_", "debug_"))
    )
