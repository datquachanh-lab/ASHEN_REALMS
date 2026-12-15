import hashlib, json, pathlib, re, subprocess, sys

P = pathlib.Path
server = P(sys.argv[1])
sha = hashlib.sha256(server.read_bytes()).hexdigest().upper()
if sha != '9CD431F4B77D66A3BD565C01720DAE617843684A363C4D9AD2EAB590F8450819':
    raise ValueError('Expected Paper 1.21.4 build 232 runtime JAR')
if not __debug__:
    raise RuntimeError("Run without -O")

def inspect(name):
    return subprocess.check_output(
        ['javap', '-classpath', str(server), '-p', '-c', 'net.minecraft.world.entity.' + name],
        text=True, encoding='utf8', errors='replace')

def method(code, name):
    sections = re.split(r'(?m)^  (?=\S)', code)
    matches = [part for part in sections if name in part.splitlines()[0]]
    assert len(matches) == 1, name
    return {int(offset): op for offset, op in re.findall(r'(?m)^\s*(\d+):\s+(.+)$', matches[0])}

checked = {}
def verify(name, body, expected):
    for offset, needles in expected.items():
        assert all(token in body[offset] for token in needles.split('|')), (name, offset, body[offset])
    checked[name] = sorted(expected)

attack = method(inspect('player.Player'), 'void attack(net.minecraft.world.entity.Entity);')
verify('Player.attack', attack, {529:'ItemTags.SWORDS',575:'hurtOrSimulate:',578:'istore|16',580:'iload|16',
    582:'ifeq|1580',757:'ifeq|1034',910:'ENTITY_SWEEP_ATTACK',913:'knownCause:',918:'hurtServer:'})
entity = method(inspect('Entity'), 'boolean hurtOrSimulate(')
verify('Entity.hurtOrSimulate', entity, {8:'instanceof|ServerLevel',11:'ifeq|30',24:'hurtServer:',27:'goto|35',35:'ireturn'})
golem = inspect('animal.IronGolem')
verify('IronGolem.hurtServer',method(golem,'boolean hurtServer('),
       {10:'AbstractGolem.hurtServer:',13:'istore|5',15:'iload|5',17:'ifeq|38',38:'iload|5',40:'ireturn'})
assert ' boolean actuallyHurt(' not in golem
for cls in ['animal.AbstractGolem','PathfinderMob','Mob']:
    assert not re.search(r' boolean (hurtServer|actuallyHurt)\(',inspect(cls))
living = inspect('LivingEntity')
verify('LivingEntity.hurtServer',method(living,'boolean hurtServer('),{
    210:'actuallyHurt:',213:'ifne|218',216:'iconst_0',217:'ireturn',
    282:'actuallyHurt:',285:'ifne|290',288:'iconst_0',289:'ireturn'})
verify('LivingEntity.actuallyHurt',method(living,'boolean actuallyHurt('),{
    11:'isCancelled:',14:'ifeq|19',17:'iconst_0',18:'ireturn'})
print(json.dumps(dict(runtimeJar=sha, offsets=checked, scope='Static branch landmarks for cancelled primary on iron golem only'),indent=2))
