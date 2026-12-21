from pathlib import Path as P
import sqlite3, gzip,io,struct,uuid
uid='597b8668-c570-3381-8404-90fc22d4c220'
def setup(root):
 global db,dat,f
 server=P('.runtime_sandbox')/root/'server'
 db=server/'plugins/AshenRPG/ashen_realms.db'
 dat=server/'floor_01_valthera/playerdata'/(uid+'.dat')
 assert db.is_file() and dat.is_file() and not list(db.parent.glob('*.db-*'))
 f=sqlite3.connect(db.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
def rows(q,args=()):return f.execute(q,args).fetchall()
def nbt(dat):
 s=io.BytesIO(gzip.decompress(dat.read_bytes()))
 def num(c):return struct.unpack('>'+c,s.read(struct.calcsize('>'+c)))[0]
 def word():return s.read(num('H')).decode('utf8',errors='replace')
 def get(k):
  if 1<=k<=6:return num('xbhiqfd'[k])
  if k==7:return s.read(num('i'))
  if k==8:return word()
  if k==9:
   t=num('B');return [get(t) for _ in range(num('i'))]
  if k==10:
   obj={}
   while (t:=num('B')):
    name=word();obj[name]=get(t)
   return obj
  if k in (11,12):return [get(k-8) for _ in range(num('i'))]
  raise ValueError(k)
 assert num('B')==10
 word()
 return get(10)
import hashlib,json
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(root):
 setup(root)
 try:
  assert rows("pragma quick_check")==[('ok',)]
  assert rows("select max(version) from schema_migrations")==[(4,)]
  assert rows("select race,player_class,gender from players where uuid=?",(uid,))==[('human','vanguard','MALE')]
  assert rows("select generation_id from character_generations where uuid=?",(uid,))==[(1,)]
  player=nbt(dat)
  assert player['Health']>0 and uuid.UUID(bytes=struct.pack('>4i',*player['UUID']))==uuid.UUID(uid)
  items={}
  ledger={}
  for tx,act,payload,h,state,gen in rows("select tx_id,action,payload_json,payload_hash,state,owner_generation_id from item_tx_ledger where owner_uuid=?",(uid,)):
   assert state=='DELIVERED' and gen==1 and hashlib.sha256(payload.encode()).hexdigest()==h
   ledger[tx]=(act,json.loads(payload),h)
  for slot,part in enumerate(['boots','leggings','chestplate','helmet'],100):
   [(instance,template,tier,dur,rev,owner,gen)]=rows("select instance_id,template_id,tier,durability,revision,i.owner_uuid,owner_generation_id from item_instances i join player_equipment e using(instance_id) where e.owner_uuid=? and e.slot=?",(uid,part.upper()))
   assert (template,tier,owner,gen)==('armor_ashen_'+part,1,uid,1)
   [(item,pdc)]=[(i,c) for i in player['Inventory'] for c in [i.get('components',{}).get('minecraft:custom_data',{}).get('PublicBukkitValues',{})] if c.get('ashenrpg:item_instance_id')==instance]
   assert item['Slot']==slot and item['count']==1 and item['id']=='minecraft:iron_'+part
   assert [pdc['ashenrpg:'+k] for k in ('item_template_id','item_revision','item_owner','character_generation')]==[template,rev,uid,gen]
   [craft]=[v for a,v,h in ledger.values() if a=='CRAFT_T1' and v.get('instanceId')==instance]
   assert craft['tier']=='T1' and craft['templateId']==template
   hits=sorted([(v['revision'],v,tx,h) for tx,(a,v,h) in ledger.items() if a=='DEATH_DURABILITY_V1' and v.get('instanceId')==instance])
   assert len(hits)==rev
   for n,(r,v,tx,h) in enumerate(hits,1):
    assert (r,v['previousRevision'],v['owner'],v['generation'],v['slot'],v['template'])==(n,n-1,uid,1,part.upper(),template)
    assert v['previousDurability']==v['durability']+10 and v['durability']==dur+10*(rev-n)
    [parent]=[q for a,q,_ in ledger.values() if a=='DEATH_DURABILITY_V1' and {'instance':instance,'tx':tx,'hash':h} in q.get('children',[])]
    assert (parent['deathId'],parent['snapshotHash'])==(v['deathId'],v['snapshotHash'])
   items[part]=dict(slot=slot,tier=tier,durability=dur,revision=rev,receipt_count=len(hits),instance_hash=hashlib.sha256(instance.encode()).hexdigest())
  return dict(items=items,ledger_entries=len(ledger),db=digest(db),playerdata=digest(dat))
 finally:f.close()

if __name__=='__main__':
 before=verify('m3_kp_session')
 assert before==verify('m35_vanguard_f5')
 print(json.dumps(before,indent=2))
