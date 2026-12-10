from PIL import Image, ImageDraw
from pathlib import Path
import json
root=Path('demo/assets'); out=root/'pixel_monsters'; ink='#2b2537'; gold='#d6b46c'; white='#f0e7d5'; light='#bbb9c9'
def R(d,b,c,o=None):d.rectangle(b,fill=c,outline=o)
def E(d,b,c,o=ink,w=1):d.ellipse(b,fill=c,outline=o,width=w)
def P(d,p,c,o=ink):d.polygon(p,fill=c,outline=o)
def draw(k,s,f):
 im=Image.new('RGBA',(32,32),(0,0,0,0));d=ImageDraw.Draw(im);y=([0,-1,0,1][f] if s=='Idle' else [1,0,-1,0][f] if s=='Walk' else 0)
 if k=='slime':
  E(d,(5,14+y,26,28),'#5fa69b',ink,2);E(d,(8,16+y,23,24+y),'#88d0b4',None);R(d,(10,19+y,13,21+y),ink);R(d,(19,19+y,22,21+y),ink);R(d,(11,19+y,12,19+y),white);R(d,(20,19+y,21,19+y),white);R(d,(14,24+y,18,25+y),'#3c6467')
 elif k=='goblin':
  P(d,[(8,10+y),(2,6+y),(6,15+y),(10,14+y)],'#73a45d');P(d,[(23,10+y),(30,6+y),(26,15+y),(22,14+y)],'#73a45d');E(d,(7,6+y,24,21+y),'#8eae66');R(d,(10,13+y,13,15+y),ink);R(d,(19,13+y,22,15+y),ink);R(d,(11,13+y,12,13+y),white);R(d,(20,13+y,21,13+y),white);R(d,(12,21+y,21,27+y),'#6c4c4a',ink);R(d,(13,23+y,20,24+y),gold);R(d,(13,27+y,16,30+y),'#4d3c46');R(d,(18,27+y,21,30+y),'#4d3c46');wx=23+(4 if s=='Attack_1' and f>1 else 0);P(d,[(wx,14+y),(wx+2,11+y),(wx+4,14+y),(wx+2,20+y)],'#c8c8d2');R(d,(wx+1,19+y,wx+3,20+y),gold)
 elif k=='bat':
  y+=9
  if f%2==0 or s=='Attack_1':P(d,[(13,y+3),(7,y-3),(1,y),(4,y+8),(1,y+12),(10,y+11),(14,y+14)],'#63577d');P(d,[(19,y+3),(25,y-3),(31,y),(28,y+8),(31,y+12),(22,y+11),(18,y+14)],'#63577d')
  else:P(d,[(13,y+3),(9,y-1),(7,y+10),(13,y+14)],'#63577d');P(d,[(19,y+3),(23,y-1),(25,y+10),(19,y+14)],'#63577d')
  E(d,(12,y+2,20,y+16),'#3d324b');P(d,[(13,y+4),(12,y-2),(16,y+3)],'#554264');P(d,[(18,y+3),(21,y-2),(20,y+5)],'#554264');R(d,(13,y+7,14,y+8),'#eaa681');R(d,(18,y+7,19,y+8),'#eaa681');R(d,(13,y+7,13,y+7),'#c45a60');R(d,(19,y+7,19,y+7),'#c45a60')
 elif k=='wolf':
  E(d,(5,14+y,24,27+y),'#657387');E(d,(9,15+y,21,24+y),'#8994a3',None);P(d,[(20,17+y),(25,10+y),(30,12+y),(28,21+y),(23,23+y)],'#87919f');P(d,[(24,12+y),(24,6+y),(28,12+y)],'#526176');R(d,(27,16+y,30,18+y),'#c99a7d');P(d,[(7,18+y),(2,12+y),(4,21+y),(8,23+y)],'#58677c')
  for x in (8,12,19,22):R(d,(x,25+y+(f%2 if s=='Walk' else 0),x+2,30),'#526176')
 elif k=='orc':
  E(d,(7,7+y,24,23+y),'#62855a');R(d,(9,10+y,22,14+y),'#829b67');R(d,(10,14+y,13,16+y),ink);R(d,(19,14+y,22,16+y),ink);R(d,(11,14+y,12,14+y),'#c45a60');R(d,(20,14+y,21,14+y),'#c45a60');P(d,[(12,18+y),(14,18+y),(13,22+y)],white);P(d,[(18,18+y),(20,18+y),(19,22+y)],white);R(d,(7,22+y,24,28+y),'#5b4548');R(d,(9,23+y,22,25+y),'#806056');R(d,(10,25+y,21,26+y),gold);R(d,(5,22+y,9,25+y),'#80758a',ink);R(d,(22,22+y,26,25+y),'#80758a',ink);wx=26+(3 if s=='Attack_1' and f>1 else 0);R(d,(wx,14+y,wx+2,25+y),'#70513e');R(d,(wx-2,12+y,wx+5,16+y),'#94816b',ink)
 else:
  P(d,[(11,18+y),(3,8+y),(5,25+y),(12,29+y)],'#702b3c');P(d,[(21,18+y),(29,8+y),(27,25+y),(20,29+y)],'#702b3c');P(d,[(8,14+y),(4,2+y),(13,10+y)],'#9c4a4e');P(d,[(20,14+y),(28,2+y),(19,10+y)],'#9c4a4e');E(d,(9,7+y,23,23+y),'#7b3342',ink,2);R(d,(12,11+y,14,13+y),'#ffe087');R(d,(19,11+y,21,13+y),'#ffe087');P(d,[(9,21+y),(6,27+y),(10,31+y),(23,31+y),(26,27+y),(23,21+y)],'#552939');P(d,[(11,22+y),(16,20+y),(21,22+y),(19,28+y),(14,28+y)],'#f1a653');R(d,(14,23+y,18,26+y),'#ffe48a');P(d,[(22,29+y),(28,31),(30,28),(29,26)],'#8b3c4a')
 # More readable silhouettes and distinct material accents at native pixel scale.
 if k=='slime':
  E(d,(8,16+y,23,27+y),'#4d8179',None);R(d,(9,16+y,11,18+y),'#c1f0d0');R(d,(12,18+y,13,19+y),'#e1f8df');R(d,(20,22+y,23,23+y),'#6db8a1');R(d,(14,25+y,19,26+y),'#35595f')
 elif k=='goblin':
  R(d,(8,8+y,12,10+y),'#b1c87b');R(d,(20,8+y,23,10+y),'#789450');R(d,(9,17+y,12,19+y),'#6e9356');R(d,(20,17+y,23,19+y),'#6e9356');R(d,(14,22+y,19,23+y),'#a98059');R(d,(15,24+y,18,25+y),'#382e3b');R(d,(28,12+y,29,18+y),'#eff0dd');R(d,(27,12+y,29,13+y),'#fff1bf')
 elif k=='bat':
  for px in (4,25):
   d.line((px,y+6,px+4,y+10),fill='#9382a7',width=1);d.line((px+1,y+10,px+5,y+13),fill='#75678c',width=1)
  R(d,(14,y+9,15,y+10),'#ffdb9b');R(d,(18,y+9,19,y+10),'#ffdb9b');P(d,[(14,y+13),(16,y+17),(18,y+13)],'#eee1ce')
 elif k=='wolf':
  P(d,[(21,12+y),(24,7+y),(27,12+y)],'#b1bac3');R(d,(21,15+y,22,17+y),'#f5d896');R(d,(24,15+y,25,17+y),'#f5d896');P(d,[(24,18+y),(29,18+y),(26,21+y)],'#ded1bc');R(d,(25,18+y,28,19+y),'#342f3b');R(d,(8,28+y,10,30),'#c3ac8b');R(d,(20,28+y,22,30),'#c3ac8b')
 elif k=='orc':
  R(d,(8,11+y,23,12+y),'#9caf76');R(d,(8,18+y,23,19+y),'#3e5a46');P(d,[(11,18+y),(14,18+y),(13,22+y)],'#ead9b9');P(d,[(18,18+y),(21,18+y),(19,22+y)],'#ead9b9');R(d,(12,23+y,19,24+y),'#a68b54');R(d,(15,23+y,17,25+y),'#f0c96e');R(d,(5,22+y,8,24+y),'#b39a73');R(d,(23,22+y,26,24+y),'#b39a73');R(d,(wx+1,13+y,wx+2,14+y),'#c8bca6')
 else:
  d.line((6,11+y,9,16+y,8,22+y),fill='#b35b5b',width=1);d.line((26,11+y,23,16+y,24,22+y),fill='#b35b5b',width=1)
  R(d,(11,9+y,13,10+y),'#ffdb90');R(d,(20,9+y,22,10+y),'#ffdb90');R(d,(13,14+y,14,15+y),'#e56559');R(d,(19,14+y,20,15+y),'#e56559')
  P(d,[(13,20+y),(15,21+y),(14,24+y)],'#f6dcae');P(d,[(18,21+y),(20,20+y),(19,24+y)],'#f6dcae')
  R(d,(13,22+y,19,23+y),'#f6c36c');R(d,(14,25+y,18,26+y),'#ea8b49')
 if s=='Hurt':
  ov=Image.new('RGBA',(32,32),(255,220,215,0));ov.putalpha(im.getchannel('A').point(lambda a:int(a*.45)));im=Image.alpha_composite(im,ov)
 if s=='Dead':
  h=max(7,25-f*5);small=im.resize((32,h),Image.Resampling.NEAREST);im=Image.new('RGBA',(32,32),(0,0,0,0));im.alpha_composite(small,(0,32-h))
 if k=='demon':im=im.resize((64,64),Image.Resampling.NEAREST)
 return im.resize((128,128),Image.Resampling.NEAREST)
for k in ['slime','goblin','bat','wolf','orc','demon']:
 folder=out/('Demon_Lord' if k=='demon' else k.capitalize());folder.mkdir(parents=True,exist_ok=True)
 for s in ['Idle','Walk','Attack_1','Hurt','Dead']:
  sheet=Image.new('RGBA',(512,128),(0,0,0,0))
  for f in range(4):
   frame=draw(k,s,f).resize((128,128),Image.Resampling.NEAREST)
   sheet.alpha_composite(frame,(128*f,0))
  sheet.save(folder/f'{s}.png')
items=Image.new('RGBA',(256,256),(0,0,0,0));entries=[]
for i in range(64):
 c,r=i%8,i//8;t=Image.new('RGBA',(32,32),(0,0,0,0));d=ImageDraw.Draw(t);metal=['#c88445','#c7cbd0','#d6b46c','#8296ad','#9673b2','#708c89','#b75754','#8d694f'][c]
 if r==0:
  if i<3:E(d,(8,7,24,24),metal);E(d,(11,10,21,21),None,gold,1);R(d,(15,10,17,21),gold);name=['Copper Coin','Silver Coin','Relic Shard'][i]
  elif i in (3,4):R(d,(12,6,19,9),gold,ink);P(d,[(11,9),(20,9),(22,22),(18,26),(11,23)],'#a94f55' if i==3 else '#486eaa');R(d,(13,12,19,15),'#e9a0a0' if i==3 else '#99c8e8');name='Health Potion' if i==3 else 'Mana Potion'
  elif i==5:R(d,(6,12,26,25),'#77553e',ink);R(d,(7,10,25,14),gold,ink);R(d,(14,15,18,22),gold,ink);name='Treasure Chest'
  elif i==6:R(d,(8,6,23,26),'#cfbf9e',ink);R(d,(11,10,20,12),'#51485f');R(d,(11,15,20,16),'#51485f');R(d,(11,19,18,20),'#51485f');name='Ancient Scroll'
  else:P(d,[(16,5),(24,12),(22,22),(16,27),(9,21),(8,12)],'#775e9a');R(d,(15,11,17,21),gold);R(d,(11,15,21,17),gold);name='Mystic Rune'
 elif r in (1,2):
  if c<5:R(d,(15,5,17,22),metal,ink);P(d,[(14,7),(16,3),(18,7)],light);R(d,(11,12,21,14),gold,ink);R(d,(15,23,17,27),'#72513f',ink);R(d,(13,25,19,27),gold,ink)
  elif c<7:P(d,[(7,10),(14,6),(16,10),(14,22),(7,24)],'#755538');P(d,[(25,10),(18,6),(16,10),(18,22),(25,24)],'#755538');R(d,(15,6,17,25),gold)
  else:R(d,(15,6,17,24),'#76583e',ink);R(d,(9,5,23,10),metal,ink);R(d,(11,7,21,8),light)
  name=f'Weapon {i-7:02d}'
 elif r==3:P(d,[(7,22),(7,12),(10,7),(16,5),(22,7),(25,12),(25,22)],metal);R(d,(10,13,22,19),'#51485f',ink);R(d,(14,8,18,11),gold);name=f'Helmet {c+1}'
 elif r==4:P(d,[(8,7),(13,8),(16,11),(19,8),(24,7),(26,13),(22,25),(10,25),(6,13)],metal);R(d,(14,12,18,22),gold);R(d,(10,15,12,18),light);R(d,(21,15,23,18),light);name=f'Armor {c+1}'
 elif r==5:
  if c<4:P(d,[(9,8),(14,5),(18,9),(22,6),(25,10),(23,18),(19,23),(11,23),(8,17)],metal);R(d,(12,12,21,15),light);name=f'Gloves and Boots {c+1}'
  else:E(d,(8,8,24,24),None,gold,2);P(d,[(16,9),(22,15),(16,22),(10,15)],'#9d80c9');name=f'Ring or Amulet {c+1}'
 elif r==6:
  if c<4:E(d,(8,9,24,25),metal);P(d,[(8,13),(14,5),(19,9),(24,13),(17,16),(12,20)],light);R(d,(12,21,21,23),ink);name=f'Monster Material {c+1}'
  else:R(d,(7,10,25,23),'#6b5341',ink);R(d,(10,8,22,13),gold,ink);R(d,(14,14,18,20),metal,ink);name=f'Key or Bag {c+1}'
 else:
  if c<4:P(d,[(16,4),(25,12),(22,24),(16,28),(10,24),(7,12)],metal);P(d,[(16,8),(21,13),(19,21),(16,24),(12,21),(11,13)],light);name=f'Shield or Gem {c+1}'
  else:E(d,(7,7,25,25),None,gold,2);E(d,(11,11,21,21),metal,ink,1);R(d,(14,13,18,19),white);name=f'Charm or Relic {c+1}'
 items.alpha_composite(t,(c*32,r*32));entries.append({'id':i,'name':name,'x':c,'y':r})
(root/'items').mkdir(exist_ok=True);items.save(root/'items/item_icons.png');(root/'items/item_icons.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf-8')
ui=Image.new('RGBA',(256,128),(0,0,0,0))
for i in range(32):
 c,r=i%8,i//8;t=Image.new('RGBA',(32,32),(0,0,0,0));d=ImageDraw.Draw(t);v=[gold,'#8fd0ed','#c886cf','#e78c6e','#96bb8c','#b5a5d2','#9b8690','#d8caab'][c]
 if c==0:P(d,[(16,4),(11,14),(15,14),(9,25),(22,12),(17,12)],v)
 elif c==1:E(d,(5,5,27,27),None,v,2);E(d,(10,10,22,22),None,gold,1);R(d,(14,12,18,20),v)
 elif c==2:R(d,(8,7,23,24),v,ink);R(d,(13,3,18,9),light,ink);R(d,(12,14,19,16),white)
 elif c==3:P(d,[(16,4),(22,15),(19,25),(13,25),(10,15)],v);R(d,(14,12,18,17),gold)
 elif c==4:R(d,(6,8,26,25),v,ink);R(d,(10,5,22,10),gold,ink);R(d,(14,14,18,21),ink)
 elif c==5:R(d,(7,5,24,27),'#827694',ink);R(d,(10,9,21,11),light);R(d,(10,14,20,15),gold);R(d,(10,19,18,20),light)
 elif c==6:P(d,[(16,5),(24,12),(22,22),(16,27),(10,22),(8,12)],'#735e95');R(d,(15,10,17,21),gold);R(d,(11,14,21,16),gold)
 else:E(d,(7,7,25,25),v,ink,2);R(d,(13,11,19,21),ink);R(d,(10,14,22,17),ink)
 ui.alpha_composite(t,(c*32,r*32))
(root/'ui').mkdir(exist_ok=True);ui.save(root/'ui/ui_icons.png');(root/'ui/ui_icons.json').write_text(json.dumps({'size':32,'columns':8,'rows':4,'icons':['bolt','nova','heal','smite','chest','scroll','relic','skull','portal','map','quest','coin','hp','mp','armor','attack','shield','inventory','settings','boss','key','potion','bag','star','rune','boot','ring','helmet','sword','staff','heart','mana']},indent=2),encoding='utf-8')
print('6 monster families, 30 strips, 64 loot icons, 32 UI icons')
