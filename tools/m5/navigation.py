"""One navigation survey on the stopped, verified V4 town sandbox. No gameplay saves or clients."""
from town_accept import *
import subprocess, socket, csv, re
def prepare(home=False,arena=False):
    verify_source()
    assert c.verify('residents','false')==read(root/'towns.json')['worlds']
    name='fit' if arena else 'homecheck' if home else 'navigation'
    probe='ArenaMapProbe' if arena else 'NavigationProbe'
    log=c.dst/(name+'.log')
    assert not log.exists()
    if home:assert c.pf.sha(c.dst/'navigation.log')==read(root/'navigation.json')['sha']['navigation.log']
    plugins=c.server/'plugins'
    assert c.pf.sha(plugins/'AshenRPG.jar')==c.pf.sha(jar)
    assert not list(c.server.rglob('playerdata/*.dat'))
    with socket.socket() as sock:sock.bind(('127.0.0.1',25755))
    out=c.dst/name
    out.mkdir(exist_ok=True)
    args=(c.dst/'resident.args').read_text().splitlines()[:7]
    args[6]='"'+out.as_posix()+'"'
    argfile=c.dst/(name+'.args')
    argfile.write_text('\n'.join(args+['review/m4/probe/BossHealthProbe.java',f'tools/m5/{probe}.java']))
    subprocess.run(['javac','@'+str(argfile)],check=True)
    (out/'plugin.yml').write_text(f'name: {probe}\nversion: "1"\napi-version: "1.21.4"\nmain: qa.{probe}\ndepend: [AshenRPG, ValtheraVisuals]\n')
    artifact=plugins/(probe+'.jar')
    assert not artifact.exists()
    subprocess.run(['jar','cf',str(artifact),'-C',str(out),'.'],check=True)
    archived=c.dst/'ResidentProbe.jar'
    assert not archived.exists() and c.pf.sha(plugins/archived.name)==read(root/'towns.json')['sha'][archived.name]
    (plugins/archived.name).rename(archived)
    try:c.boot(False,fit=arena,navigation=not arena,homecheck=home)
    finally:
        if log.exists() and 'All dimensions are saved' in log.read_text(errors='replace'):
            artifact.rename(c.dst/('HomeProbe.jar' if home else artifact.name))
            archived.rename(plugins/archived.name)
if __name__=='__main__' and sys.argv[1:]==['--localhost']:prepare()
if __name__=='__main__' and sys.argv[1:]==['--home']:prepare(True)
