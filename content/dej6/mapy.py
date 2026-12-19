"""Orientační mapy na současném pobřeží Natural Earth, bez hranic států."""
import json
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
land=json.loads(Path('coast').read_text())['features']
def label(x,y,t,size=27,color='#152d42',anchor='mm'):
 d.text((x,y),t,font=ImageFont.truetype('DejaVuSans.ttf',size),anchor=anchor,fill=color,stroke_width=2,stroke_fill='white')
for name,title,left,top,scale,points in [
 ('vychod','Od Nilu k čínským řekám',18,48,11,[('Gíza',31.13,29.98,-40,-40),('Uruk',45.64,31.32,0,-45),('Mohendžodaro',68.14,27.33,0,50),('Si-an',108.94,34.34,-10,-48)]),
 ('recke','Kolem Egejského moře',19,42,155,[('Mykény',22.75,37.73,-102,28),('Athény',23.73,37.98,85,-10),('Sparta',22.43,37.07,-76,50),('Knóssos',25.16,35.3,100,0),('Trója',26.24,39.96,50,-40),('Thermopyly',22.54,38.8,-75,-44)]),
 ('rim','Řím a Kartágo',5,46,74,[('Řím',12.49,41.89,-72,10),('Kartágo',10.32,36.85,-84,32),('Sicílie',14.1,37.5,72,48),('Kanny',16.13,41.3,74,0)])]:
 h=dict(recke=1480,rim=1120,vychod=560)[name]
 im=Image.new('RGB',(1260,h),'#b5dfef');d=ImageDraw.Draw(im)
 def xy(x,y):return round((x-left)*scale),round(75+(top-y)*scale*1.25)
 for f in land:
  g=f['geometry'];coords=g['coordinates']
  for ring in (coords if g['type']=='Polygon' else [v[0] for v in coords]):
   d.polygon([xy(x,y) for x,y in ring],fill='#f3e5bc',outline='#65756b',width=2)
 d.rectangle((0,0,1260,73),'#152d42');d.text((30,15),title,font=ImageFont.truetype('DejaVuSans.ttf',34),fill='white')
 d.text((1140,16),'S ↑',font=ImageFont.truetype('DejaVuSans.ttf',32),fill='white')
 for t,x,y,dx,dy in points:
  a,b=xy(x,y);d.line((a,b,a+dx,b+dy),'#992f1f',3);d.ellipse((a-9,b-9,a+9,b+9),'#992f1f','white',2);label(a+dx,b+dy,t,30)
 im.save(name+'.webp',quality=91)
im=Image.new('RGB',(1140,330),'#f8f3e5');d=ImageDraw.Draw(im)
for i,t in enumerate(['před naším letopočtem','našeho letopočtu']):
 x=285+i*570;label(x,64,t,34);col=['#a83724','#145668'][i];d.line((x-270,160,x+270,160),col,7)
 for j in range(3):
  a=x+(j-1)*180;d.ellipse((a-14,146,a+14,174),col);label(a,220,str(j+1 if i else 3-j),40)
label(570,287,'Mezi rokem 1 př. n. l. a rokem 1 n. l. není rok nula.',27)
im.save('osa.webp',lossless=True)
