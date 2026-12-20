"""Vlastní schémata fyziky 6, CC0. Výstup do pracovní složky."""
from PIL import Image,ImageFont,ImageDraw
from math import sin,cos
import random
N='#142E47';B='#1265a0';G='#007762';A='#b24312';L='#cadee2';W='white'
def text(x,y,t,z=30,c=N,a='mm'):
 d.text((x,y),str(t),font=ImageFont.truetype('DejaVuSans.ttf',z),anchor=a,fill=c)
def line(a,b,c=N,w=3):d.line([a,b],fill=c,width=w)
def start(title,h=650):
 global im,d
 im=Image.new('RGB',(1100,h),'#f8fafc');d=ImageDraw.Draw(im)
 d.rectangle((0,0,1100,88),N);text(40,44,title,39,W,'lm')
def save(k):im.save(k+'.webp',lossless=True,method=5)
start('Jak se částice pohybují?',580)
r=random.Random(22)
for j,(name,foot) in enumerate([('Pevná látka','kmitání na místě'),('Kapalina','změny sousedů'),('Plyn','volný pohyb')]):
 x=35+j*360;text(x+155,143,name,33)
 d.rounded_rectangle((x,195,x+310,460),16,W,N,4)
 pts=[]
 for i in range(20):
  if j==0:a,b=x+87+i%5*34,326+i//5*32
  else:
   while True:
    a,b=x+r.randint(24,286),r.randint(341 if j==1 else 219,435)
    if all((a-u)**2+(b-v)**2>27**2 for u,v in pts):break
  pts.append((a,b))
  t=r.random()*6.28
  length=[14,23,42][j]
  if j==2:t=0 if a<150+x else 3.14
  line((a,b),(a+cos(t)*length,b+sin(t)*length),A,5)
  d.ellipse((a-10,b-10,a+10,b+10),fill=B)
 text(x+155,517,foot,27)
save('castice')
start('Odečet na pravítku',460)
d.rectangle((50,242,1050,390),'#ffedc5',N,3)
for i in range(101):
 x=80+9.4*i;line((x,242),(x,242+(69 if i%10==0 else 47 if i%5==0 else 25)),N,2)
 if not i%10:text(x,345,i//10)
text(991,422,'cm')
x,y=80+23*9.4,80+87*9.4
d.rectangle((x,142,y,201),B)
for a in x,y:line((a,125),(a,269),A,4)
save('meritko')
start('Co se vejde do 1 dm²?')
for i in range(10):
 for j in range(10):
  x=80+i*44;y=148+j*44;d.rectangle((x,y,x+44,y+44),'#ffb762' if j==0 else '#d3eff1',N,2)
text(300,119,'10 cm',26);text(300,614,'1 dm',25)
for i,t in enumerate(['1 políčko = 1 cm²','10 políček v řadě','10 řad nad sebou','10 × 10 = 100','1 dm² = 100 cm²']):text(790,180+i*88,t,36,G if i==4 else N)
save('sit')
start('Kolik vody kámen vytlačil?',712)
for x,v,t in [(260,40,'Před ponořením'),(800,56,'Po ponoření')]:
 text(x,145,t,32);y=634-v*6
 d.rectangle((x-100,y,x+100,634),'#98dced')
 d.line([(x-100,200),(x-100,634),(x+100,634),(x+100,200)],N,5)
 for i in range(0,71,2):
  b=634-6*i;line((x+100,b),(x+(61 if i%10 else 30),b),N,2)
  if i%10==0:text(x+120,b,i,24,N,'lm')
 text(x+138,177,'ml',25)
 d.line([(x-98,y-9),(x-65,y),(x+65,y),(x+98,y-9)],B,4)
 line((x-145,y),(x+52,y),A,3)
 if v==56:d.polygon([(x-72,602),(x-62,495),(x-22,458),(x+44,504),(x+66,588),(x+25,632),(x-47,632)],'#657488',N)
text(550,674,'Jeden malý dílek odpovídá 2 ml.',27)
save('valec')
start('Vážení bez vynulování misky',525)
for x,m in [(285,145),(815,395)]:
 d.rounded_rectangle((x-192,286,x+192,438),21,N)
 d.rectangle((x-123,319,x+123,404),'#deffeb')
 text(x,362,str(m)+' g',50)
 if m==395:d.polygon([(x-124,184),(x+124,184),(x+88,278),(x-88,278)],'#7bd8ea')
 d.line([(x-150,124),(x-90,280),(x+90,280),(x+150,124)],B,9)
 text(x,478,'Prázdná miska' if m==145 else 'Miska s vodou')
save('vahy')
start('Stejný objem 1 cm³ • různá hmotnost',570)
for i in range(9):
 x=225+i*94;line((x,120),(x,465),L,2);text(x,494,i,25)
for i,(t,v) in enumerate([('voda',1),('hliník',2.7),('železo',7.9)]):
 y=176+i*114;text(196,y,t,33,N,'rm');d.rectangle((225,y-28,225+94*v,y+28),[B,G,A][i]);text(241+94*v,y,str(v).replace('.',','),29,N,'lm')
text(940,534,'hmotnost (g)',25)
save('hustoty')
start('Teplota vzduchu • modelová měření',740)
for i in range(-4,11,2):
 y=456-28*i;line((120,y),(998,y),N if i==0 else L,3);text(92,y,str(i).replace('-','−'),26,N,'rm')
text(104,127,'°C',27);line((120,154),(120,571))
pts=[]
for i,v in enumerate([-2,4,8,6]):
 x=200+241*i;y=456-v*28;line((x,155),(x,572),L,2)
 pts.append((x,y));text(x,610,f'{8+2*i}.00',28);text(x,677,str(v).replace('-','−')+' °C',29,G)
text(80,610,'čas',24);text(80,677,'údaj',24)
d.line(pts,fill=B,width=7)
for x,y in pts:d.ellipse((x-11,y-11,x+11,y+11),A)
save('graf')
start('Jak dlouhá je část hodiny?',550)
for i,m in enumerate([6,18,30]):
 y=175+i*114;text(104,y,['0,1 h','0,3 h','0,5 h'][i],32)
 d.rectangle((206,y-27,926,y+27),L);d.rectangle((206,y-27,206+m*12,y+27),G)
 for k in range(11):line((206+k*72,y-28),(206+k*72,y+28),W,3)
 text(1004,y,str(m)+' min',26)
text(550,497,'Jeden díl = 6 minut     •     celý pruh = 60 minut',29)
save('hodina')
