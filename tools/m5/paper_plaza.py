"""Reload the saved M4 frame in a fresh localhost copy to inspect floor collision."""
from pathlib import Path
import subprocess,socket,shutil
import paper_frame as host
src=host.dst
dst=host.sandbox/'m4_valthera_plaza02'
server=dst/'server'
assert not dst.exists() and 'All dimensions are saved' in (src/'paper.log').read_text(errors='replace')
assert not list((src/'server/plugins/AshenRPG').glob('ashen_realms.db-*'))
props=set((src/'server/server.properties').read_text().splitlines())
assert {'server-ip=127.0.0.1','server-port=25755','enable-rcon=false','enable-query=false','resource-pack='}<=props
assert (src/'hosts').read_text().strip()=='127.0.0.1 localhost'
assert all(not (p.stat().st_file_attributes & 1024) for p in (src/'server').rglob('*'))
assert shutil.disk_usage(src).free>2_000_000_000
with socket.socket() as sock:sock.bind(('127.0.0.1',25755))
dst.mkdir()
(dst/'probe').mkdir()
args=(src/'probe.args').read_text().replace('FrameSurvey.java','PlazaSurvey.java').replace('m4_valthera_frame02/probe','m4_valthera_plaza02/probe')
assert (dst/'probe').as_posix() in args
(dst/'probe.args').write_text(args)
subprocess.run(['javac','@'+str(dst/'probe.args')],check=True)
(dst/'probe/plugin.yml').write_text((src/'probe/plugin.yml').read_text().replace('FrameSurvey','PlazaSurvey'))
shutil.copytree(src/'server',server,ignore=shutil.ignore_patterns('logs','session.lock','.paper-remapped','FrameSurvey.jar'))
shutil.copyfile(src/'hosts',dst/'hosts')
subprocess.run(['jar','cf',str(server/'plugins/PlazaSurvey.jar'),'-C',str(dst/'probe'),'.'],check=True)
host.dst,host.server=dst,server
host.run(True)
