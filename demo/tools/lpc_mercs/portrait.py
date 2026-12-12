import sys
from PIL import Image,ImageDraw
import numpy as np
BG={'merc_spear':(120,40,30),'merc_nun':(110,20,30),'merc_archer':(60,40,30),'merc_mage':(30,70,95)}
for d,c in BG.items():
  s=Image.open(f'out/{d}/대기.png').crop((0,384,192,576))
  bb=s.getbbox();cx=96;top=bb[1]
  # mage crown is tall: start a bit higher
  S=44;crop=s.crop((cx-S//2,top-2,cx+S//2,top-2+S))
  bg=Image.new('RGBA',(256,256))
  a=np.zeros((256,256,4),np.uint8)
  yy,xx=np.mgrid[0:256,0:256];r=np.hypot(xx-128,yy-110)/180
  k=np.clip(1-r,0,1)[...,None]
  a[...,:3]=(np.array(c)*k*1.3+np.array([14,12,11])*(1-k)).clip(0,255);a[...,3]=255
  bg=Image.fromarray(a)
  # pixelate bg into 8px blocks for pixel tone
  bg=bg.resize((32,32),Image.NEAREST).resize((256,256),Image.NEAREST)
  up=crop.resize((S*6,S*6),Image.NEAREST)
  sh=Image.new('RGBA',up.size,(0,0,0,0));al=np.asarray(up)[...,3]
  shad=np.zeros((*al.shape,4),np.uint8);shad[...,3]=(al>0)*140
  sh=Image.fromarray(shad)
  x=(256-up.width)//2;y=12
  bg.alpha_composite(sh,(x+6,y+6));bg.alpha_composite(up,(x,y))
  bg.convert('RGB').save(f'out/{d}.jpg',quality=92)
