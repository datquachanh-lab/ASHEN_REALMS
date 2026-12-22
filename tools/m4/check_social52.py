"""Offline checks for the two-player Townwalk52 copy. Never open a running DB."""
import argparse
import json
from uuid import UUID
from check_skydive_sale import ROOT, check, closed_copy
from economy_reconcile import audit, digest, identities, money, require, snapshot

RUN = ROOT.parent / 'm4_townwalk52'
DB = 'server/plugins/AshenRPG/ashen_realms.db'
BEFORE = '0b3f7d0ae0b84a5410357eadf6144d03cf7a84f053c5b5ce45aafd4981ea4223'
JAR = 'b9b3ff793b3c77e12dfa63cce224ec22c0b92a6207654df22285decb7e50dff8'


def unchanged(before, after):
    def members(data):
        # Login can refresh the timestamp. No character action belongs in this read-only exercise.
        return {p['uuid']: {k: v for k, v in p.items() if k != 'updated_at'} for p in data['players']}
    require(members(before) == members(after), 'changed profile, guild or gold')
    require(identities(before, 2) == identities(after, 2), 'changed generation')
    for table in ('material_balances', 'item_tx_ledger', 'auction_listings'):
        require(sorted(json.dumps(r, sort_keys=True) for r in before[table]) ==
                sorted(json.dumps(r, sort_keys=True) for r in after[table]), 'changed ' + table)


def review(after_hash=None, restart_hash=None):
    require(restart_hash is None or after_hash is not None, 'missing first run hash')
    check()
    require(digest(RUN / 'server/plugins/AshenRPG.jar') == JAR, 'wrong candidate')
    prior = snapshot(ROOT / DB, BEFORE)
    if after_hash is None:
        require(not (RUN / 'paper.log').exists(), 'already started')
        before = snapshot(RUN / DB, BEFORE)
        require(all(p['tutorial_completed'] and p['player_class'] and not p['guild_id']
                    for p in before['players']), 'not eligible')
        return {'copyVerified': True, 'client': 'NOT_RUN'}
    data = closed_copy(RUN, BEFORE, after_hash)
    seed = snapshot(ROOT / 'fresh/fixture.db',
                    '94c9ef492510dcd09377299f2bb2357737bea862f0b74a08a71f8f36de538bc1')
    result = audit(seed, data, previous=prior, expected_players=2)
    old = {p['username']: p['uuid'] for p in prior['players']}
    require(old == {p['username']: p['uuid'] for p in data['players']}, 'changed identity')
    a, b = old['Scale04A'], old['Scale04B']
    guilds = {p['guild_id'] for p in data['players']}
    require(len(guilds) == 1 and None not in guilds, 'guild membership not confirmed')
    prefix, founder, generation, nonce, name = guilds.pop().split(':', 4)
    require((prefix, founder, generation, str(UUID(nonce)), name) ==
            ('ar1', a, '1', nonce, 'Dawnwatch'), 'guild mismatch')
    require(result['receipts'] == 5 and result['openLots'] == 0, 'unexpected activity')
    rows = [r for r in data['item_tx_ledger'] if r['action'] == 'DIRECT_TRADE_V1']
    require(len(rows) == 2, 'missing trade pair')
    trade = json.loads(rows[0]['payload_json'])
    require(trade['id'] == '5621cadd-95df-4821-ad41-d6063785f906', 'unexpected trade ID')
    require(trade['left']['session']['uuid'] == a and trade['right']['session']['uuid'] == b,
            'wrong trade direction')
    wallet = money(data, identities(data, 2))
    require([wallet[u, 1, k] for u in (a, b) for k in ('gold', 'stone_t3')] ==
            [120, 9, 30, 1], 'unexpected final balances')
    if restart_hash is not None:
        restart = RUN.with_name('m4_townwalk52r')
        require(digest(restart / 'server/plugins/AshenRPG.jar') == JAR, 'wrong restart candidate')
        after = closed_copy(restart, after_hash, restart_hash)
        unchanged(data, after)
        result['afterRestart'] = audit(seed, after, previous=data, expected_players=2)
    return dict(result, guild=name, trade=trade['id'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--after-sha256', help='Townwalk52 DB SHA-256 after clean exit')
    parser.add_argument('--restart-sha256', help='Townwalk52R DB SHA-256 after clean exit')
    args = parser.parse_args()
    print(json.dumps(review(args.after_sha256, args.restart_sha256), indent=2))
