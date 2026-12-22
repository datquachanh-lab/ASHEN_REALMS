"""Read only the two sealed snapshots of the Townwalk46 client run."""
from pathlib import Path
import json
from economy_reconcile import audit, identities, money, require, snapshot

ROOT = Path('.runtime_sandbox/m4_townwalk46')
LOT = '84535081-3c14-4c5c-8a04-bfa93505cd86'


def check():
    seed = snapshot(ROOT / 'fresh/fixture.db',
                    '94c9ef492510dcd09377299f2bb2357737bea862f0b74a08a71f8f36de538bc1')
    final = snapshot(ROOT / 'server/plugins/AshenRPG/ashen_realms.db',
                     '0b3f7d0ae0b84a5410357eadf6144d03cf7a84f053c5b5ce45aafd4981ea4223')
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
    return dict(result, lot=LOT, sellerOfflineAtConfirmation=True)


if __name__ == '__main__':
    print(json.dumps(check(), indent=2))
