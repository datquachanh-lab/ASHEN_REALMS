"""Validate the immutable seven-region bundle on a separate stopped-copy sandbox."""
from quest_edition import read,inspect,refs,source
import paper_frame as pf
from pathlib import Path
import subprocess,json,shutil,sys
pf.dst=dst=pf.sandbox/'m4_questD'
pf.server=server=dst/'server'
base=pf.sandbox/'questD'
src=pf.src
rows=read(base/'manifest.json')
def validate():
    assert __debug__ and len(rows)==7
    for n,q in enumerate(rows,1):
        assert q['world']==source(n)['world'] and q['floor']==n and len(q['files'])==36
        assert q['sites']==[list(p) for p in refs(n)]
        for k,v in q['files'].items():
            assert k.startswith(q['world']+'/region/') and len(Path(k).parts)==3
            assert pf.sha(base/k)==v
def start(extra=None,pads=None):
    validate()
    pf.preflight()
    dst.mkdir()
    (dst/'probe').mkdir()
    args=(src/'probe.args').read_text().splitlines()[:7]
    args[6]='"'+(dst/'probe').as_posix()+'"'
    (dst/'probe.args').write_text('\n'.join(args+['tools/m5/QuestSurvey.java']))
    subprocess.run(['javac','@'+str(dst/'probe.args')],check=True)
    (dst/'probe/plugin.yml').write_text('name: QuestSurvey\nversion: "1"\napi-version: "1.21.4"\nmain: qa.QuestSurvey\ndepend: [AshenRPG]\n')
    worlds={src/'server'/q['world'] for q in rows}
    if extra:worlds.update(src/'server'/w for w in extra)
    def ignore(path,names):
        omit={'session.lock','logs','.paper-remapped','GroundjoinProbe.jar'}
        if Path(path) in worlds:omit.update(['region','poi','entities'])
        return set(names)&omit
    shutil.copytree(src/'server',server,ignore=ignore)
    shutil.copyfile(src/'hosts',dst/'hosts')
    subprocess.run(['jar','cf',str(server/'plugins/QuestSurvey.jar'),'-C',str(dst/'probe'),'.'],check=True)
    with (server/'sites.tsv').open('x') as f:
        for q in rows:
            w=q['world']
            shutil.copytree(base/w/'region',server/w/'region')
            assert all(pf.sha(server/k)==v for k,v in q['files'].items())
            for site,leg in zip(q['sites'],q['quest']):
                assert site[3]==leg['site']
                print(w,*site,*leg['end'],sep='\t',file=f)
        if extra:
            assert dst.name=='m4_nexus04'
            for w,(path,entries) in extra.items():
                shutil.copytree(path/'region',server/w/'region')
                for x,z in entries:print(w,x,100,z,'lectern',x,100,z+1,sep='\t',file=f)
    if pads:
        with (server/'pads.tsv').open('x') as f:
            for row in pads:print(*row,sep='\t',file=f)
    pf.run()

def verify():
    validate()
    log=(dst/'paper.log').read_text(errors='replace')
    assert 'All dimensions are saved' in log and 'frame-end sites=19' in log
    assert all(s not in log for s in ['frame-error','joined the game','logged in with entity'])
    lines=[s.split('site-ok ',1)[1] for s in log.splitlines() if '[QuestSurvey] site-ok ' in s]
    expect=(server/'sites.tsv').read_text().splitlines()
    assert len(lines)==len(expect)==19 and all(s.startswith(t+' ') for s,t in zip(lines,expect))
    for q in rows:
        after=inspect(q['floor'],server)
        assert after['walks']==q['walks'] and json.loads(json.dumps(after['quest']))==q['quest']
    files=['paper.log','server/paper-1.21.4.jar','server/plugins/AshenRPG.jar','server/plugins/QuestSurvey.jar','server/sites.tsv']
    with (dst/'checked.json').open('x') as f:json.dump(dict(sha256={k:pf.sha(dst/k) for k in files},sites=lines,after_save='identical paths'),f,indent=2)
if __name__=='__main__':
    if sys.argv[1:]==['--localhost']:start()
    else:assert sys.argv[1:]==['--verify']
    verify()
