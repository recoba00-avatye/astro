import json,os,sys
sys.argv=['x'];import merc
from PIL import Image
import numpy as np
spec=json.load(open('spec.json'))['gunner']
body=spec['body']
def layers(items):
    L=[]
    for name,color in items:
        for l in merc.item_layers(name,body,color):l['item']=name;L.append(l)
    return L
noW=[i for i in spec['items'] if not i[0].startswith('weapon')]
LA=layers(noW);LW=layers([i for i in spec['items'] if i[0].startswith('weapon')])
merc.need(sorted({l['path'] for l in LA+LW}))
S={a:merc.sheet(LA,a) for a in ['walk','hurt','thrust']}
W={a:merc.sheet(LW,a) for a in ['walk','thrust']}
out='OUT2';os.makedirs(out,exist_ok=True)
def pick(src,cols):
    o=Image.new('RGBA',(1536,768))
    for i,c in enumerate(cols):
        for r in range(4):
            sr=0 if src.height==192 else r
            o.alpha_composite(src.crop((c*192,sr*192,c*192+192,sr*192+192)),(i*192,r*192))
    return o
FR={'대기':('walk',[0]),'걷기':('walk',range(1,9)),'점프':('walk',range(1,9)),'죽음':('hurt',range(6)),'피격':('hurt',[0,1,0]),
    '공격':('thrust',[3,4,4,4,5,5]),'스킬':('thrust',[1,2,3,4,4,5,5,6])}
hand={}
for n,(a,cols) in FR.items():
    pick(S[a],cols).save(f'{out}/{n}.png')
    if a in W:
        wp=pick(W[a],cols);arr=np.asarray(wp)[...,3]
        tab=[]
        for r in range(4):
            row=[]
            for i in range(len(cols)):
                m=arr[r*192:(r+1)*192,i*192:(i+1)*192]>0
                ys,xs=np.nonzero(m)
                row.append([int(xs.mean()),int(ys.mean())] if len(xs) else [96,100])
            tab.append(row)
        hand[n]=tab
json.dump(hand,open(f'{out}/hand.json','w'))
print(json.dumps(hand))
