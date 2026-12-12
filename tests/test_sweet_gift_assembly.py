import unittest
from unittest.mock import patch

from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app import beta_inventory, models, schemas
from app.api.profile import assemble_sweet_gift
from app.db import Base
from app.gift_fragments import GIFT_FRAGMENT_CODES
from app.sweet_gifts import GIFTS


class GiftAssemblyTest(unittest.TestCase):
    def setUp(self):
        engine = create_engine("sqlite://")
        self.addCleanup(engine.dispose)
        Base.metadata.create_all(engine)
        self.db = Session(engine)
        self.addCleanup(self.db.close)
        self.user = models.User(telegram_id=822200000001, first_name="Gift test")
        self.db.add(self.user)
        self.items = {}
        for variant in GIFTS:
            for prefix in ("sweet_fragment_", "sweet_gift_"):
                code = prefix + variant
                item = models.Item(code=code, name=code, category="Test")
                self.db.add(item)
                self.items[code] = item
        self.db.commit()

    def assemble(self, fragment, key):
        return assemble_sweet_gift(schemas.OpenLootboxRequest(
            item_id=fragment.id, request_id=key), self.user, self.db)

    def test_beta_credits_each_kind_once_and_keeps_demo_fragments(self):
        with patch("app.api.profile.beta.enabled", return_value=True):
            for variant in GIFTS:
                with self.subTest(variant=variant):
                    fragment = self.items["sweet_fragment_" + variant]
                    gift = self.items["sweet_gift_" + variant]
                    key = "test_request_" + variant
                    first = self.assemble(fragment, key)
                    replay = self.assemble(fragment, key)
                    self.assertEqual(first.item.id, gift.id)
                    self.assertTrue(replay.replayed)
                    self.db.expire_all()
                    state = beta_inventory.read_progress(self.db, self.user.id)
                    quantities = beta_inventory.visible_quantities(state)
                    self.assertEqual(quantities[gift.code], 2)
                    self.assertEqual(quantities[fragment.code], 10)
                    self.assertEqual(self.db.query(models.InventoryItem).count(), 0)
                    self.assemble(fragment, key + "_second")
                    self.assertEqual(beta_inventory.visible_quantities(state)[gift.code], 3)

    def test_live_consumes_ten_and_is_idempotent(self):
        fragment = self.items[next(iter(GIFT_FRAGMENT_CODES))]
        variant = GIFT_FRAGMENT_CODES[fragment.code]
        gift = self.items["sweet_gift_" + variant]
        stack = models.InventoryItem(user_id=self.user.id, item_id=fragment.id, quantity=12)
        self.db.add(stack)
        self.db.commit()
        with patch("app.api.profile.beta.enabled", return_value=False):
            first = self.assemble(fragment, "live_test_first")
            self.assertEqual(first.item.id, gift.id)
            self.assertEqual(first.remaining_fragments, 2)
            self.assertTrue(self.assemble(fragment, "live_test_first").replayed)
            with self.assertRaises(HTTPException) as err:
                self.assemble(fragment, "live_test_second")
            self.assertEqual(err.exception.status_code, 400)
            self.assertEqual(stack.quantity, 2)
            self.assertEqual(self.db.query(models.InventoryItem).filter_by(item_id=gift.id).one().quantity, 1)


if __name__ == "__main__":
    unittest.main()
