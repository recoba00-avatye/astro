import json,os,glob,subprocess,sys
import numpy as np
from PIL import Image
R='/tmp/lpc';SS=R+'/spritesheets';SD=R+'/sheet_definitions'
def defn(name):
    fs=glob.glob(f'{SD}/**/{name}.json',recursive=True);assert fs,name
    return json.load(open(fs[0]))
PAL={}
def pal(mat,name):
    k=(mat,name)
    if k not in PAL:
        P={}
        for f in glob.glob(f'{R}/palette_definitions/{mat}/{mat}_*.json'):P.update({a:b for a,b in json.load(open(f)).items() if a not in P})
        PAL[k]=P.get(name)
        if PAL[k] is None: raise SystemExit(f'no palette {mat}/{name}: {sorted(P)[:60]}')
    return PAL[k]
def hx(c):c=c.lstrip('#');return tuple(int(c[i:i+2],16) for i in (0,2,4))
def recolor(im,groups):
    a=np.asarray(im).copy()
    for g,tgt in groups:
        src=g.get('source') or pal(g['material'],g.get('base') or json.load(open(f"{R}/palette_definitions/{g['material']}/meta_{g['material']}.json"))['base'])
        if tgt is None:continue
        dst=pal(g['material'],tgt) if isinstance(tgt,str) else tgt
        mask={}
        for s,d in zip(src,dst):
            s=hx(s);m=(a[...,0]==s[0])&(a[...,1]==s[1])&(a[...,2]==s[2])&(a[...,3]>0);mask[d]=m
        for d,m in mask.items():a[m,:3]=hx(d)
    return Image.fromarray(a)
def need(paths):
    subprocess.run(['git','-C',R,'sparse-checkout','add',*[f'spritesheets/{p}*' for p in paths]],check=True,capture_output=True)
def item_layers(name,body,color):
    d=defn(name);out=[]
    rc=d.get('recolors')
    groups=[]
    if rc:
        if 'material' in rc: groups=[(rc,color if not isinstance(color,dict) else color.get('color_1'))]
        else: groups=[(v,(color or {}).get(k)) for k,v in rc.items()]
    for k,L in d.items():
        if not k.startswith('layer_'):continue
        p=L.get(body)
        if not p:continue
        out.append(dict(z=L['zPos'],path=p,custom=L.get('custom_animation'),variant=None if rc else color,groups=groups))
    return out
def load(L,anim):
    p=L['path'];cands=[]
    if L['custom']:
        if L['custom'] not in (anim+'_oversize',anim+'_128'):return None
        cands=[f'{SS}/{p}{L["variant"]}.png'] if L['variant'] else []
        cands+=sorted(glob.glob(f'{SS}/{p}*.png'))[:1]
    else:
        if L['variant']:cands=[f'{SS}/{p}{anim}/{L["variant"]}.png']
        cands+=[f'{SS}/{p}{anim}.png']
        if not L['variant']:cands+=sorted(glob.glob(f'{SS}/{p}{anim}/*.png'))[:1]
    for c in cands:
        if os.path.isfile(c):
            im=Image.open(c).convert('RGBA')
            if L['groups'] and not L['variant']:im=recolor(im,L['groups'])
            return im
    return None
FR={'walk':9,'hurt':6,'spellcast':7,'thrust':8,'shoot':13}
def sheet(layers,anim):
    fr=FR[anim];rows=1 if anim=='hurt' else 4
    cv=Image.new('RGBA',(fr*192,rows*192))
    over={id(L) for L in layers if L['custom'] in (anim+'_oversize',anim+'_128')}
    # items that have an oversize layer for this anim skip their normal layers
    for L in sorted(layers,key=lambda l:l['z']):
        if L.get('item') in {l.get('item') for l in layers if id(l) in over} and not L['custom']:continue
        im=load(L,anim)
        if im is None:continue
        if L['custom'] and L['custom'].endswith('_128'):
            for r in range(min(rows,im.height//128)):
                for f in range(min(fr,im.width//128)):
                    cv.alpha_composite(im.crop((f*128,r*128,f*128+128,r*128+128)),(f*192+32,r*192+32))
        elif L['custom']:
            cv.alpha_composite(im.crop((0,0,min(im.width,cv.width),min(im.height,cv.height))))
        else:
            for r in range(min(rows,im.height//64)):
                for f in range(min(fr,im.width//64)):
                    cv.alpha_composite(im.crop((f*64,r*64,f*64+64,r*64+64)),(f*192+64,r*192+64))
    return cv
def build(spec,out):
    body=spec['body'];layers=[]
    for name,color in spec['items']:
        for L in item_layers(name,body,color):L['item']=name;layers.append(L)
    need(sorted({L['path'] for L in layers}))
    S={a:sheet(layers,a) for a in ['walk','hurt','spellcast','thrust','shoot']}
    os.makedirs(out,exist_ok=True)
    def pick(src,cols,rows4=True):
        o=Image.new('RGBA',(1536,768))
        for i,c in enumerate(cols):
            for r in range(4):
                sr=0 if src.height==192 else r
                o.alpha_composite(src.crop((c*192,sr*192,c*192+192,sr*192+192)),(i*192,r*192))
        return o
    W=S['walk'];H=S['hurt']
    pick(W,[0]).save(f'{out}/대기.png')
    pick(W,range(1,9)).save(f'{out}/걷기.png')
    pick(W,range(1,9)).save(f'{out}/점프.png')
    pick(H,range(6)).save(f'{out}/죽음.png')
    pick(H,[0,1,0]).save(f'{out}/피격.png')
    atk=spec['atk']
    A={'thrust':pick(S['thrust'],range(8)),'shoot':pick(S['shoot'],[1,3,5,6,7,9,10,12]),'spellcast':pick(S['spellcast'],range(7))}
    A[spec['atk']].save(f'{out}/공격.png');A[spec['skill']].save(f'{out}/스킬.png')
if __name__=='__main__':
    specs=json.load(open(sys.argv[1]))
    for k in sys.argv[3:] or specs:build(specs[k],f'{sys.argv[2]}/{k}')
