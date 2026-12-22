"""Mutation checks against in-memory rows. No database or Paper required."""
from copy import deepcopy
import unittest

from check_social52 import unchanged


class SocialRestartTest(unittest.TestCase):
    def setUp(self):
        self.before = {
            'players': [dict(uuid=u, username=u, guild_id='team', gold=g, race='Human',
                             gender='M', player_class='Vanguard', updated_at=1)
                        for u, g in [('A', 120), ('B', 30)]],
            'character_generations': [dict(uuid=u, generation_id=1) for u in 'AB'],
            'material_balances': [dict(owner_uuid=u, owner_generation_id=1,
                                       material_id='stone_t3', quantity=q)
                                  for u, q in [('A', 9), ('B', 1)]],
            'item_tx_ledger': [dict(tx_id=u, payload_json='{}', state='DELIVERED',
                                    owner_uuid=u, owner_generation_id=1) for u in 'AB'],
            'auction_listings': []
        }

    def test_read_only_login_and_row_order(self):
        after = deepcopy(self.before)
        after['players'][0]['updated_at'] += 1
        for rows in after.values():
            rows.reverse()
        unchanged(self.before, after)

    def test_each_field_is_protected(self):
        for table, rows in self.before.items():
            if not rows:
                continue
            for field in rows[0]:
                if table == 'players' and field == 'updated_at':
                    continue
                with self.subTest(table=table, column=field):
                    after = deepcopy(self.before)
                    after[table][0][field] = None
                    with self.assertRaises(ValueError):
                        unchanged(self.before, after)

    def test_missing_or_duplicate_receipt_and_reopened_lot(self):
        for change in ('missing', 'duplicate', 'reopened'):
            after = deepcopy(self.before)
            if change == 'missing':
                after['item_tx_ledger'].pop()
            elif change == 'duplicate':
                after['item_tx_ledger'].append(after['item_tx_ledger'][0])
            else:
                after['auction_listings'].append(dict(id='stale'))
            with self.assertRaises(ValueError):
                unchanged(self.before, after)


if __name__ == '__main__':
    unittest.main()
