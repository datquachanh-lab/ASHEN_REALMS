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


def review(after_hash=None):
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
    require(trade['left']['session']['uuid'] == a and trade['right']['session']['uuid'] == b,
            'wrong trade direction')
    wallet = money(data, identities(data, 2))
    require([wallet[u, 1, k] for u in (a, b) for k in ('gold', 'stone_t3')] ==
            [120, 9, 30, 1], 'unexpected final balances')
    return dict(result, guild=name, trade=trade['id'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--after-sha256', help='Townwalk52 DB SHA-256 after clean exit')
    print(json.dumps(review(parser.parse_args().after_sha256), indent=2))
