"""The player-facing character collection and the inputs for its mesh exporter."""
from dataclasses import dataclass

CHARACTER_SLOTS = ("head", "torso", "legs", "feet", "cape")
COMMON, RARE, EPIC, LEGENDARY = "Обычный", "Редкий", "Эпический", "Легендарный"


@dataclass(frozen=True)
class Garment:
    code: str
    slot: str
    name: str
    rarity: str
    finish: str
    primary: str
    detail: str
    starter: bool = False

    @property
    def thumbnail(self) -> str:
        return f"/static/img/wardrobe/{self.code}.webp"

    @property
    def tier(self) -> str:
        if self.rarity == LEGENDARY:
            return "super_special"
        return "normal" if self.rarity == COMMON else "special"


COLLECTION = (
    Garment("wardrobe_head_crop", "head", "Короткая стрижка", COMMON, "crop", "#292a32", "#343641", True),
    Garment("wardrobe_head_cap", "head", "Голубая кепка", COMMON, "cap", "#4278a4", "#223d59"),
    Garment("wardrobe_head_beanie", "head", "Молочная шапка", RARE, "beanie", "#e3d6bd", "#a99984"),
    Garment("wardrobe_head_hood", "head", "Капюшон «Полночь»", RARE, "hood", "#383953", "#9a9abd"),
    Garment("wardrobe_torso_tee", "torso", "Морская футболка", COMMON, "tee", "#40758c", "#28516b", True),
    Garment("wardrobe_torso_henley", "torso", "Льняная рубашка", COMMON, "henley", "#d8c9aa", "#908778"),
    Garment("wardrobe_torso_jacket", "torso", "Куртка «Шторм»", RARE, "zip", "#283e57", "#7eacc3"),
    Garment("wardrobe_torso_knit", "torso", "Свитер «Тундра»", RARE, "knit", "#667d65", "#e0d6b4"),
    Garment("wardrobe_legs_shorts", "legs", "Графитовые шорты", COMMON, "shorts", "#3d4b58", "#252f38", True),
    Garment("wardrobe_legs_denim", "legs", "Синие джинсы", COMMON, "denim", "#465d7b", "#7e96ae"),
    Garment("wardrobe_legs_cargo", "legs", "Штаны карго", RARE, "cargo", "#647158", "#404b39"),
    Garment("wardrobe_legs_track", "legs", "Брюки «Трасса»", RARE, "track", "#38304f", "#b1a3d0"),
    Garment("wardrobe_feet_trainers", "feet", "Белые кеды", COMMON, "trainer", "#e0e1d7", "#42586c", True),
    Garment("wardrobe_feet_leather", "feet", "Кожаные ботинки", COMMON, "boot", "#73584a", "#bda37c"),
    Garment("wardrobe_feet_hiking", "feet", "Походные ботинки", RARE, "boot", "#394746", "#a9b593"),
    Garment("wardrobe_feet_snow", "feet", "Ботинки «Иней»", RARE, "trainer", "#303d66", "#9fc5db"),
    Garment("wardrobe_cape_k", "cape", "Белый плащ «К»", RARE, "letter", "#eee9dd", "#224d79", True),
    Garment("wardrobe_cape_cube", "cape", "Плащ «Ковчег»", EPIC, "cube", "#ad3749", "#fff1dd"),
    Garment("wardrobe_cape_field", "cape", "Плащ хаки", COMMON, "plain", "#717654", "#a4a87d"),
    Garment("wardrobe_cape_ocean", "cape", "Синий плащ", COMMON, "plain", "#334e7c", "#607fa3"),
    Garment("wardrobe_cape_coal", "cape", "Графитовый плащ", COMMON, "plain", "#3b3b46", "#636375"),
    Garment("wardrobe_cape_spectrum", "cape", "Радужный плащ", RARE, "spectrum", "#34334e", "#f7e6c7"),
    Garment("wardrobe_cape_aurora", "cape", "Плащ «Северное сияние»", RARE, "aurora", "#293957", "#d9f8e5"),
)

WARDROBE_CODES = tuple(item.code for item in COLLECTION)
PREVIEW_WARDROBE = tuple(
    item.code
    for slot in CHARACTER_SLOTS
    for rarity in (COMMON, RARE)
    for item in [item for item in COLLECTION if item.slot == slot and item.rarity == rarity][:2]
)
STARTER_CODES = tuple(item.code for item in COLLECTION if item.starter)
