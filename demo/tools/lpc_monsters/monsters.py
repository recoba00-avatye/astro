import sys;sys.path.insert(0,__import__('os').path.dirname(__file__))
from compose import compose
from PIL import Image
GREEN={'hsv':(75,1.1,.8)};GRAYRED={'hsv':(-10,.6,.75)};PALE={'hsv':(190,.35,1.0)};DARK={'mul':(90,90,110)}
def L(d,z,**k): return dict(d=d,z=z,**k)
WAXE=[L('weapon/blunt/waraxe/behind',9,skip=['slash']),L('weapon/blunt/waraxe',140,skip=['slash']),dict(z=9,over={'slash':'weapon/blunt/waraxe/attack_slash/behind'}),dict(z=150,over={'slash':'weapon/blunt/waraxe/attack_slash'})]
MACE=lambda t=None:[L('weapon/blunt/mace/universal_behind',9,skip=['slash'],tint=t),L('weapon/blunt/mace',140,skip=['slash'],tint=t),dict(z=9,over={'slash':'weapon/blunt/mace/attack_slash/behind'},tint=t),dict(z=150,over={'slash':'weapon/blunt/mace/attack_slash'},tint=t)]
HALB=lambda t=None:[L('weapon/polearm/halberd/behind',9,skip=['thrust'],tint=t),L('weapon/polearm/halberd',140,skip=['thrust'],tint=t),dict(z=9,over={'thrust':'weapon/polearm/halberd/attack_thrust/behind'},tint=t),dict(z=150,over={'thrust':'weapon/polearm/halberd/attack_thrust'},tint=t)]
STAFF=lambda t=None:[L('weapon/magic/simple/background',9,tint=t),L('weapon/magic/simple/foreground',140,tint=t)]
M={
 'berserk':dict(body='muscular',atk='slash',layers=[L('body/bodies/muscular',10,tint=GRAYRED),L('head/heads/troll',100,tint=GRAYRED),L('legs/pants',20,body='male',tint={'mul':(120,60,40)}),L('feet/boots/basic',15,body='male',tint={'mul':(90,70,60)}),*WAXE]),
 'assassin':dict(atk='slash',layers=[L('body/bodies/male',10,tint={'hsv':(0,.7,.8)}),L('head/heads/human/male',100,tint={'hsv':(0,.7,.8)}),L('torso/armour/leather',60,tint=DARK),L('legs/pants',20,tint={'mul':(50,50,60)}),L('feet/boots/basic',15,tint={'mul':(50,45,50)}),L('hat/cloth/hood',120,tint={'mul':(60,40,90)}),L('weapon/sword/dagger',140),L('weapon/sword/dagger/behind',9)]),
 'minotaur':dict(body='muscular',atk='thrust',layers=[L('body/bodies/muscular',10,tint={'hsv':(5,1.3,.55)}),L('head/heads/minotaur',100,body='male',tint={'hsv':(5,1.3,.55)}),L('legs/armour/plate',20,body='male',tint={'mul':(150,120,100)}),*HALB()]),
 'frostwitch':dict(body='female',atk='spellcast',layers=[L('body/bodies/female',10,tint=PALE),L('head/heads/human/female',100,tint=PALE),L('torso/clothes/robe',35,var='blue'),L('hat/magic/wizard/base',120,var='blue'),*STAFF({'hsv':(200,1,1.1)})]),
 'storm':dict(body='female',atk='spellcast',layers=[L('body/bodies/female',10,tint={'hsv':(90,1.0,.85)}),L('head/heads/lizard',100,body='female'),L('torso/clothes/robe',35,var='purple'),*STAFF({'hsv':(50,1.4,1.2)})]),
 'lich':dict(body='male',atk='spellcast',layers=[L('body/bodies/skeleton',10),L('hat/magic/wizard/base',120,var='black'),L('cape/tattered/bg',8,tint={'mul':(110,40,40)}),L('cape/tattered/fg',110,tint={'mul':(110,40,40)}),*STAFF({'hsv':(-30,1.4,.9)})]),
 'shieldguard':dict(atk='slash',layers=[L('body/bodies/male',10),L('head/heads/human/male',100),L('torso/armour/plate',60),L('arms/armour/plate',65),L('legs/armour/plate',20),L('feet/armour/plate',15),L('hat/helmet/greathelm',120),L('shield/kite',110,var='kite_blue_gray'),*MACE()]),
 'brute':dict(body='muscular',atk='slash',layers=[L('body/bodies/muscular',10,tint={'hsv':(80,.6,.75)}),L('head/heads/frankenstein',100,tint={'hsv':(80,.6,.75)}),L('legs/pants',20,body='male',tint={'mul':(70,60,50)})]),
 'bulwark':dict(atk='thrust',layers=[L('body/bodies/male',10),L('head/heads/human/male',100),L('torso/armour/plate',60,tint={'mul':(255,215,140)}),L('arms/armour/plate',65,tint={'mul':(255,215,140)}),L('legs/armour/plate',20,tint={'mul':(255,215,140)}),L('feet/armour/plate',15,tint={'mul':(255,215,140)}),L('hat/helmet/horned',120,tint={'mul':(255,215,140)}),L('shield/scutum/paint/bg',8,tint={'mul':(170,40,40)}),L('shield/scutum/paint/fg',110,tint={'mul':(170,40,40)}),*HALB()]),
 'shaman':dict(body='male',atk='spellcast',layers=[L('body/bodies/male',10,tint=GREEN),L('head/heads/goblin',100),L('torso/clothes/longsleeve/longsleeve',35,tint={'mul':(140,170,90)}),L('legs/skirts/plain',20,tint={'mul':(110,90,60)}),*STAFF({'hsv':(100,1.2,1)})]),
 'warcrier':dict(body='muscular',atk='spellcast',layers=[L('body/bodies/muscular',10,tint={'hsv':(-5,.8,.7)}),L('head/heads/boarman',100,tint={'hsv':(-5,.8,.7)}),L('legs/pants',20,body='male',tint={'mul':(150,40,40)}),L('feet/boots/basic',15,body='male'),L('cape/solid/bg',8,tint={'mul':(180,40,30)}),L('cape/solid/fg',110,tint={'mul':(180,40,30)})]),
 'necro':dict(body='female',atk='spellcast',layers=[L('body/bodies/female',10,tint={'hsv':(260,.3,.95)}),L('head/heads/vampire',100,tint={'hsv':(260,.3,.95)}),L('torso/clothes/robe',35,var='black'),L('cape/solid/bg',8,tint={'mul':(120,20,40)}),L('cape/solid/fg',110,tint={'mul':(120,20,40)}),*STAFF({'hsv':(270,1.3,.9)})]),
}
if __name__=='__main__':
    out=sys.argv[1]; only=sys.argv[2:] or list(M)
    for k in only: compose(M[k],f'{out}/{k}'); print('built',k)
    ims=[Image.open(f'{out}/{k}/Walk.png').crop((0,384,192,576)) for k in only]
    atks=[Image.open(f'{out}/{k}/Attack.png') for k in only]
    o=Image.new('RGBA',(160*len(only),320),(70,70,70,255))
    for i,(c,a) in enumerate(zip(ims,atks)):
        o.alpha_composite(c.crop((16,16,176,176)),(i*160,0))
        f=a.width//192//2;o.alpha_composite(a.crop((f*192+16,384+16,f*192+176,576)),(i*160,160))
    o.resize((o.width*2,o.height*2),0).save(f'{out}/_preview.png')
