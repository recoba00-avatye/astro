import os,sys,colorsys,glob
from PIL import Image
import numpy as np
import os
SS=os.environ.get('LPC_SPRITESHEETS','Universal-LPC-Spritesheet-Character-Generator/spritesheets')
ATK_FR={'slash':6,'spellcast':7,'thrust':8,'shoot':13}
def find(d,anim,var=None,body='male'):
    base=f'{SS}/{d}'
    cands=[f'{base}/{body}/{anim}/{var}.png',f'{base}/{anim}/{var}.png',f'{base}/adult/{anim}/{var}.png',f'{base}/{body}/{anim}.png',f'{base}/{anim}.png',f'{base}/adult/{anim}.png']
    for c in cands:
        if c.endswith('.png') and os.path.isfile(c): return c
    for c in [f'{base}/{body}/{anim}',f'{base}/{anim}',f'{base}/adult/{anim}']:
        if os.path.isdir(c):
            fs=sorted(glob.glob(c+'/*.png'))
            if fs: return fs[0]
    return None
def tint(im,t):
    if not t: return im
    a=np.asarray(im).astype(np.float32)/255
    rgb=a[...,:3];al=a[...,3:]
    if 'mul' in t:
        m=np.array(t['mul'],np.float32)/255; rgb=rgb*m
    if 'hsv' in t:
        dh,sm,vm=t['hsv']
        r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
        mx=rgb.max(-1);mn=rgb.min(-1);d=mx-mn+1e-6
        h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))/6
        s=np.where(mx>0,(mx-mn)/(mx+1e-6),0);v=mx
        h=(h+dh/360)%1;s=np.clip(s*sm,0,1);v=np.clip(v*vm,0,1)
        i=np.floor(h*6);f=h*6-i;p=v*(1-s);q=v*(1-f*s);tt=v*(1-(1-f)*s);i=i.astype(int)%6
        out=np.stack([np.choose(i,[v,q,p,p,tt,v]),np.choose(i,[tt,v,v,q,p,p]),np.choose(i,[p,p,tt,v,v,q])],-1)
        rgb=out
    return Image.fromarray((np.concatenate([np.clip(rgb,0,1),al],-1)*255).astype(np.uint8))
def to192(im,fr):
    """64-grid sheet (fr frames x rows) -> 192 cells"""
    rows=im.height//64
    out=Image.new('RGBA',(fr*192,rows*192))
    for r in range(rows):
        for f in range(fr):
            out.alpha_composite(im.crop((f*64,r*64,f*64+64,r*64+64)),(f*192+64,r*192+64))
    return out
def layer_sheet(L,anim,body):
    """returns 192-cell sheet for anim or None"""
    fr={'walk':9,'hurt':6}.get(anim,ATK_FR.get(anim))
    if L.get('over'):  # oversize custom anim dir
        if anim not in L['over']: return None
        p=find(L['over'][anim],'',L.get('var')) if False else None
        d=f"{SS}/{L['over'][anim]}"
        fs=sorted(glob.glob(d+'/*.png')); 
        if L.get('var') and os.path.isfile(f"{d}/{L['var']}.png"): fs=[f"{d}/{L['var']}.png"]
        if not fs: return None
        im=Image.open(fs[0]).convert('RGBA'); return tint(im,L.get('tint'))
    if L.get('skip') and anim in L['skip']: return None
    p=find(L['d'],anim,L.get('var'),L.get('body',body))
    if not p: return None
    im=Image.open(p).convert('RGBA')
    return to192(tint(im,L.get('tint')),fr)
def compose(defn,out):
    body=defn.get('body','male');atk=defn['atk']
    os.makedirs(out,exist_ok=True)
    sheets={}
    for anim in ['walk','hurt',atk]:
        fr={'walk':9,'hurt':6}.get(anim,ATK_FR.get(anim))
        canvas=None
        for L in sorted(defn['layers'],key=lambda l:l['z']):
            s=layer_sheet(L,anim,body)
            if s is None: continue
            if canvas is None: canvas=Image.new('RGBA',(fr*192,4*192))
            if s.height<canvas.height:  # single row (hurt) -> repeat
                for r in range(4): canvas.alpha_composite(s.crop((0,0,min(s.width,canvas.width),192)),(0,r*192)) if False else None
                tmp=Image.new('RGBA',canvas.size)
                for r in range(4): tmp.alpha_composite(s.crop((0,0,min(s.width,canvas.width),192)),(0,r*192))
                s=tmp
            if s.width!=canvas.width:
                tmp=Image.new('RGBA',canvas.size);tmp.alpha_composite(s.crop((0,0,min(s.width,canvas.width),s.height)),(0,0));s=tmp
            canvas.alpha_composite(s)
        sheets[anim]=canvas
    W=sheets['walk'];H=sheets['hurt'];A=sheets[atk]
    W.crop((0,0,192,768)).save(f'{out}/Idle.png')
    W.crop((192,0,192*9,768)).save(f'{out}/Walk.png')
    A.save(f'{out}/Attack.png')
    H.save(f'{out}/Dead.png')
    hu=Image.new('RGBA',(576,768))
    for i,f in enumerate([0,1,0]): hu.alpha_composite(H.crop((f*192,0,f*192+192,768)),(i*192,0))
    hu.save(f'{out}/Hurt.png')
