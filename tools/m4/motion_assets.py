"""Deterministic animation-only overrides on locked M4 art. Gameplay clocks are read-only."""
import json, uuid, copy
from pathlib import Path

WINDOWS=json.loads(Path(__file__).with_name('combo_windows.json').read_bytes())

def fit_recovery(clip,window):
    """Preserve the sampled pose through the last scheduled release, then ease out sooner."""
    end=clip['length']
    anchor=window['observed']['lastStrike']/20
    limit=(window['observed']['delay']-1)/20
    if not 0<anchor<limit<end or abs(end*20-window['clipTicks'])>1e-6:
        raise ValueError(clip['name'])
    for uid,bone in clip['animators'].items():
        keys=bone['keyframes']
        for channel in ('rotation','position'):
            track=sorted((k for k in keys if k['channel']==channel),key=lambda k:k['time'])
            if not track:continue
            if any(k['interpolation']!='linear' for k in track):raise ValueError(uid)
            left=next((k for k in reversed(track) if k['time']<=anchor),None)
            right=next((k for k in track if k['time']>anchor),None)
            if right and left and left['time']<anchor:
                frame=copy.deepcopy(left)
                ratio=(anchor-left['time'])/(right['time']-left['time'])
                frame.update(time=anchor,uuid=str(uuid.uuid5(uuid.UUID(clip['uuid']),uid+channel+':recovery')))
                for axis in 'xyz':
                    a,b=[float(k['data_points'][0][axis]) for k in (left,right)]
                    frame['data_points'][0][axis]=str(round(a+ratio*(b-a),8))
                keys.append(frame)
            # A delayed first key may be blended from rest by the engine.
            # Leave that key in place when there is no left neighbour.
            pivot=right['time'] if not left and right and len(track)>1 else anchor
            if pivot>=limit:raise ValueError((uid,pivot))
            for k in track:
                if k['time']>pivot:
                    k['time']=round(pivot+(k['time']-pivot)*(limit-pivot)/(end-pivot),8)
        keys.sort(key=lambda k:k['time'])
    clip['length']=limit

ZERO=(0,0,0)
# Tuples in model space. Sway passes from chest to head and tail in opposite phases.
SERPENT={
 'idle':{'torso.p':[ZERO,(0,.7,0),ZERO],
         'head':[ZERO,(-3,3,1),ZERO],'tail':[(0,-5,0),(2,5,0),(0,-5,0)]},
 'walk':{'torso':[(0,-6,-3),ZERO,(0,6,3),ZERO,(0,-6,-3)],
         'head':[(0,6,2),(3,0,0),(0,-6,-2),(-3,0,0),(0,6,2)],
         'tail':[ZERO,(2,-17,0),ZERO,(-2,17,0),ZERO]},
 'stagger':{'torso.p':[ZERO,(0,-3,2),(0,-2,1),(0,-2,0),ZERO],
            'head':[ZERO,(-20,9,5),(-10,-8,-5),(-13,4,2),ZERO],
            'tail':[ZERO,(8,14,0),(-6,-12,0),(4,5,0),ZERO]},
 'hurt':{'torso.p':[ZERO,(0,-1,1.5),ZERO],'head':[ZERO,(14,-8,-6),ZERO]},
 'death':{'torso.p':[ZERO,(0,-2,1),(0,-10,1),(0,-15,0),(0,-14,0)],
          'torso':[ZERO,(0,4,8),(0,9,26),(0,10,50),(0,10,46)],
          'head':[ZERO,(20,0,0),(-15,3,0),(-32,10,0),(-28,8,0)],
          'tail':[ZERO,(0,-14,0),(9,-21,0),(0,-8,0),(0,-13,0)]},
 # Ray: coil, lock forward, extend the neck, recover.
 'skill_1':{'torso.p':[ZERO,(0,1,1),(0,2,3),(0,0,-3),ZERO],
            'head':[ZERO,(12,-5,0),(24,0,0),(-8,0,0),ZERO],
            'tail':[ZERO,(3,12,0),(5,24,0),(-2,8,0),ZERO]}
}

def derive(key,blob):
    m=json.loads(blob)
    changed=False
    def bones(nodes):
        for b in nodes:
            if isinstance(b,dict):
                yield b['name'],b['uuid']
                yield from bones(b['children'])
    rig=dict(bones(m['outliner']))
    for clip in m['animations']:
        name=clip['name']
        tracks=clip['animators']
        window=WINDOWS.get(key+'/'+name)
        if window and window['overlap']:
            fit_recovery(clip,window)
            changed=True
        def ident(tag):
            return str(uuid.uuid5(uuid.UUID(clip['uuid']),tag))
        if key in ('sylvaris_grove_moth','khazdrumm_crystal_bat') and name=='skill_1':
            # FAN releases on ticks 14, 17 and 20. Ease back through the recovery.
            if clip['length']!=.95 or set(tracks)!={rig['wing_l'],rig['wing_r']}:
                raise ValueError((key,name))
            clip['length']=35/20
            for side,sign in [('wing_l',1),('wing_r',-1)]:
                keys=tracks[rig[side]]['keyframes']
                template=keys[0]
                if template['channel']!='rotation':raise ValueError(key)
                keys.clear()
                for tick,angle in [(0,0),(8,44),(11,62),(14,-56),(15.5,18),(17,-62),
                                   (18.5,15),(20,-68),(24,-24),(29,9),(35,0)]:
                    frame=copy.deepcopy(template)
                    frame.update(time=tick/20,uuid=ident(side+':'+str(tick)),interpolation='linear',
                                 data_points=[dict(x='0',y='0',z=str(sign*angle))])
                    keys.append(frame)
            changed=True
        if not tracks:
            if key!='draconis_storm_serpent':raise ValueError((key,name))
            for tag,values in SERPENT[name].items():
                bone=tag.split('.')[0]
                channel='position' if tag.endswith('.p') else 'rotation'
                frames=tracks.setdefault(rig[bone],dict(name=bone,type='bone',keyframes=[]))['keyframes']
                for i,v in enumerate(values):
                    frames.append(dict(channel=channel,uuid=ident(tag+':'+str(i)),time=round(clip['length']*i/(len(values)-1),6),
                        interpolation='linear',data_points=[dict(zip('xyz',map(str,v)))]))
            changed=True
        if clip['loop']!='loop':continue
        for uid,b in tracks.items():
            keys=b['keyframes']
            for ch in ('position','rotation'):
                k=sorted((x for x in keys if x['channel']==ch),key=lambda x:x['time'])
                if not k or k[0]['data_points']==k[-1]['data_points']:continue
                if not (name=='idle' and ch=='position' and len(k)==2 and k[0]['time']==clip['length']/2 and
                        k[-1]['time']==clip['length'] and all(float(n)==0 for n in k[-1]['data_points'][0].values())):
                    raise ValueError((key,name,uid))
                start=copy.deepcopy(k[-1])
                start.update(time=0,uuid=ident(uid+':origin'))
                keys.insert(0,start)
                changed=True
    return json.dumps(m,separators=(',',':'),ensure_ascii=False).encode() if changed else blob
