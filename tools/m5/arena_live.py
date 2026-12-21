"""Towncity sandbox. No player simulation beyond presence input and physical NPC obstacles."""
from navigation import *
def plan():
    for floor in read(ROOT.parent/'m4/grade-book.json')['floors']:
        for site in floor['minis']:yield floor['world'],site['id'],*site['boss'],*site['stand']
        g=floor['guardian']
        yield floor['world'],g['id'],*g['center'],*g['rally']
def run():
    rows=list(plan())
    assert len(rows)==35 and len({r[1] for r in rows})==35
    expected=''.join('\t'.join(map(str,row))+'\n' for row in rows)
    target=c.server/'arenas.tsv'
    if target.exists():assert target.read_text()==expected
    else:target.write_text(expected)
    prepare(arena=True)
if __name__=='__main__' and sys.argv[1:]==['--localhost']:run()
