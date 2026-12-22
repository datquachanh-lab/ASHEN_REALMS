"""Reconcile the sealed Townwalk46 sale through successive closed QA12 copies."""
from pathlib import Path
import argparse
import json
from economy_reconcile import audit, identities, money, require, snapshot

ROOT = Path('.runtime_sandbox/m4_townwalk46')
LOT = '84535081-3c14-4c5c-8a04-bfa93505cd86'


def verify_restart(seed, final, restarted):
    result = audit(seed, restarted, previous=final, expected_players=2)
    require(result['receipts'] == 3 and result['openLots'] == 0, 'unexpected activity')
    require({r['uuid']: r['username'] for r in final['players']} ==
            {r['uuid']: r['username'] for r in restarted['players']}, 'changed player')
    require(dict(money(final, identities(final, 2))) ==
            dict(money(restarted, identities(restarted, 2))), 'changed wallet')
    return result


def closed_copy(run, original_hash, final_hash):
    require(len(final_hash) == 64 and all(c in '0123456789abcdef' for c in final_hash),
            'expected lowercase SHA-256')
    launch = (run / 'launch.log').read_text(encoding='utf8').splitlines()
    require(launch and launch[-1] == '0' and launch[0] == 'ashen_realms.db ' + original_hash,
            'missing copy provenance or clean exit')
    require('All I/O tasks to complete' in (run / 'paper.log').read_text(encoding='utf8'),
            'missing shutdown')
    return snapshot(run / 'server/plugins/AshenRPG/ashen_realms.db', final_hash)


def check(restart_hash=None, townwalk51_hash=None):
    require(townwalk51_hash is None or restart_hash is not None, 'missing Townwalk47c')
    seed = snapshot(ROOT / 'fresh/fixture.db',
                    '94c9ef492510dcd09377299f2bb2357737bea862f0b74a08a71f8f36de538bc1')
    sale_hash = '0b3f7d0ae0b84a5410357eadf6144d03cf7a84f053c5b5ce45aafd4981ea4223'
    final = snapshot(ROOT / 'server/plugins/AshenRPG/ashen_realms.db', sale_hash)
    result = audit(seed, final, expected_players=2)
    actors = {r['username']: r['uuid'] for r in seed['players']}
    require(set(actors) == {'Scale04A', 'Scale04B'}, 'pair')
    a, b = actors['Scale04A'], actors['Scale04B']
    for data, balances in [(seed, [0, 10, 150, 0]), (final, [150, 8, 0, 2])]:
        gen = identities(data, 2)
        require(gen == {a: 1, b: 1}, 'wrong life')
        wallet = money(data, gen)
        require([wallet[u, 1, k] for u in (a,b) for k in ('gold','stone_t3')] == balances, 'wallet')
    ledger = final['item_tx_ledger']
    require(len(ledger) == 3 and not final['auction_listings'], 'settlement')
    require({r['request_key'] for r in ledger} == {'lot1/' + LOT}, 'lot')
    require({r['action']:r['owner_uuid'] for r in ledger} ==
            {'AH_OPEN_V1':a, 'AH_SELL_V1':a, 'AH_BUY_V1':b}, 'roles')
    events = []
    for line in (ROOT / 'server/logs/latest.log').read_text(encoding='utf8').splitlines():
        _, marker, message = line.partition('] [Server thread/INFO]: ')
        if not marker: continue
        if message == 'Scale04A joined the game': events.append('join')
        if message == 'Scale04A left the game': events.append('quit')
        if message.startswith('Scale04B issued server command: /ah confirm '): events.append('confirm')
    require(events == ['join','quit','confirm','join','quit'], 'seller availability')
    if restart_hash is not None:
        restarted = closed_copy(ROOT.parent / 'm4_townwalk47c', sale_hash, restart_hash)
        result['afterRestart'] = verify_restart(seed, final, restarted)
        if townwalk51_hash is not None:
            last = closed_copy(ROOT.parent / 'm4_townwalk51', restart_hash, townwalk51_hash)
            result['afterTownwalk51'] = verify_restart(seed, restarted, last)
    return dict(result, lot=LOT, sellerOfflineAtConfirmation=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--qa12-sha256', help='Expected SHA-256 of the closed Townwalk47c DB')
    parser.add_argument('--townwalk51-sha256', help='Also verify the next closed copy against Townwalk47c')
    args = parser.parse_args()
    print(json.dumps(check(args.qa12_sha256, args.townwalk51_sha256), indent=2))
