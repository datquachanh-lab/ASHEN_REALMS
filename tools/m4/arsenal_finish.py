from arsenal_costs import *
previous=base/'costs-02'
proof=json.loads(Path('review/m4/arsenal-costs.json').read_bytes())
assert all(sha(Path(k))==v for k,v in proof['hashes'].items())
dest=base/('finish-'+sys.argv[1])
if __name__=='__main__':
    dest.mkdir()
    args=dest/'fixture.args'
    args.write_text((previous/'fixture.args').read_text().replace(previous.resolve().as_posix(),dest.resolve().as_posix()))
    files=[shutil.copyfile(p,dest/p.name) for p in [*previous.glob('*.java'),Path('review/m4/probe/ArsenalFinish.java')]]
    subprocess.run(['javac','-encoding','UTF-8','-proc:none','@'+str(args),'-d',str(dest),*map(str,files)],check=True)
    with (dest/'actors.txt').open('x') as f:
        for job in data['jobs']:
            k=job['job']
            p=previous/k/'batch/fixture.db'
            assert not list(p.parent.glob('*.db-*')) and sha(p)==proof['hashes'][p.as_posix()]
            (dest/k).mkdir()
            shutil.copyfile(p,dest/k/p.name)
            print(k,job['owner'],file=f)
    log=dest/'finish.log'
    with log.open('x') as f:
        proc=subprocess.run(['java','-Xmx384m','@'+str(args),'com.ashenrealms.rpg.database.ArsenalFinish',str(dest)],stdout=f,stderr=subprocess.STDOUT)
    lines=log.read_text(errors='replace').splitlines()
    print(*([l for l in lines if l.startswith(('farm ','finish '))] if not proc.returncode else lines[-16:]),sep='\n')
    assert all(sha(Path(k))==v for k,v in proof['hashes'].items())
    sys.exit(proc.returncode)
