"""Původní výukové grafy, souřadnice v pixelech. Spuštění v adresáři médií."""
from math import sin, cos, radians, tan
from PIL import Image, ImageDraw, ImageFont

ink, blue, teal, red, gold = '#132e49','#2464a4','#007768','#b73b28','#ffc660'
paper, pale, grid = '#faf9f2','#e1efed','#b5cdd1'
fonts = {}
def text(x,y,s,size=32,color=ink,strong=False):
    key=size,strong
    if key not in fonts:
        fonts[key]=ImageFont.truetype('DejaVuSans'+('-Bold' if strong else '')+'.ttf',size)
    draw.text((x,y),str(s),fill=color,font=fonts[key],anchor='mm')
def line(a,b,color=ink,w=4):
    draw.line([a,b],fill=color,width=w)
def disk(x,y,r,c):
    draw.ellipse((x-r,y-r,x+r,y+r),fill=c)
def start(title,subtitle):
    global im,draw
    im=Image.new('RGB',(1200,780),paper)
    draw=ImageDraw.Draw(im)
    draw.rectangle((0,0,1200,118),fill=ink)
    text(600,43,title,44,'white',True)
    text(600,91,subtitle,28,'#bfeae7')
def save(key):
    im.save(key+'.webp',quality=93,method=6)

start('Od Slunce k Neptunu','Pořadí planet • velikosti a rozestupy nejsou v měřítku')
for j,(group,names) in enumerate([('Kamenné planety','Merkur Venuše Země Mars'),('Obří planety','Jupiter Saturn Uran Neptun')]):
    y=300+j*300
    text(600,y-125,group,34,teal,True)
    for i,name in enumerate(names.split()):
        n=i+4*j
        x=160+293*i
        r=[26,43,45,33,78,67,48,47][n]
        disk(x,y,r,['#90827c','#d69346',blue,'#bd5239','#bb7757','#d8af64','#58bfc2','#35519d'][n])
        if n==5:draw.arc((x-108,y-20,x+108,y+20),0,180,ink,8)
        text(x,y+113,f'{n+1}. {name}',31,ink,True)
save('poradi')

start('Polední stín v Nečíně','Stejná tyč vysoká 1 m • vodorovný povrch • přibližné hodnoty')
for j,(angle,label,length) in enumerate([(64,'Červen','0,49 m'),(17,'Prosinec','3,27 m')]):
    x=228+445*j
    y=547
    end=x+130/tan(radians(angle))
    text(x+50,190,label,36,ink,True)
    line((x-130,y),(end+40,y),teal,5)
    line((x,y),(end,y),blue,15)
    line((x,y),(x,y-130),ink,12)
    line((x-60,y-130-60*tan(radians(angle))),(end,y),red,5)
    disk(x-60,y-130-60*tan(radians(angle)),27,gold)
    text(x-59,y-64,'1 m',26)
    text((x+end)/2,y+57,length,32,blue,True)
text(600,706,'Červená čára ukazuje směr paprsku, modrá délku stínu.',31)
save('stin')

start('Měsíc během jednoho cyklu','Pohled ze severní polokoule • zjednodušená orientace')
for i,name in enumerate(['Nov','První čtvrť','Úplněk','Poslední čtvrť']):
    x=155+i*295
    disk(x,350,112,ink)
    if i:draw.pieslice((x-107,243,x+107,457),[-1,-90,0,90][i],[0,90,360,270][i],fill=gold)
    text(x,530,name,30,ink,True)
    text(x,587,['0 dní','asi 7 dní','asi 15 dní','asi 22 dní'][i],29,blue)
text(600,702,'Přibližně po 29,5 dnech nastane další nov.',32,teal,True)
save('faze')

start('Stejný okamžik, jiné datum','Model pevných časových posunů • výchozí čas 15. ledna ve 22.00 UTC')
for j,(zone,h,day) in enumerate([('UTC − 5','17.00','15. ledna'),('UTC','22.00','15. ledna'),('UTC + 1','23.00','15. ledna'),('UTC + 5:30','03.30','16. ledna')]):
    x=156+j*296
    draw.rounded_rectangle((x-131,215,x+131,575),20,fill=pale if j!=3 else '#ffe6d7')
    text(x,282,zone,32,ink,True)
    text(x,399,h,56,blue if j!=3 else red,True)
    text(x,506,day,32)
text(600,675,'Po půlnoci přičti jeden kalendářní den.',33,teal,True)
save('pasma')

start('Jak číst zeměpisnou síť','Výřez sítě • sever nahoře • jedna buňka má 10° × 10°')
for j in range(-4,5):
    x=600+j*111
    line((x,202),(x,682),red if not j else grid,5 if not j else 2)
    text(x,164,str(abs(j)*10)+'°'+(' Z' if j<0 else ' V' if j>0 else ''),25,red if not j else ink)
for j in range(-3,4):
    y=442-j*80
    line((156,y),(1044,y),teal if not j else grid,5 if not j else 2)
    text(90,y,str(abs(j)*10)+'°'+(' J' if j<0 else ' S' if j>0 else ''),25)
for j,k,label in [(1,2,'A'),(-3,-1,'B'),(1,-2,'C')]:
    x,y=600+j*111,442-k*80
    disk(x,y,13,blue)
    text(x+33,y-23,label,35,blue,True)
text(600,733,'Zeleně rovník • červeně nultý poledník',29)
save('sit')

start('Vrstevnice jednoho kopce','Pohled shora • výškový interval 20 m • nadmořské výšky v metrech')
for i in range(5):
    l,r,t,b=115+i*135,1080-i*48,165+i*48,702-i*48
    draw.ellipse((l,t,r,b),fill=['#e1f1d8','#d6e7c2','#f1e4b7','#efcf9b','#e6b586'][i],outline='#826235',width=4)
    text((l+r)/2,t+24,200+i*20,24)
disk(773,451,8,ink)
text(775,488,'293',30,ink,True)
text(70,434,'A',45,blue,True)
text(1125,434,'B',45,blue,True)
text(600,741,'Ze které strany je výstup na vrchol strmější?',30)
save('kopec')

start('Plán cesty k rybníku','Modelová krajina • vzdálenosti porovnávej s grafickým měřítkem')
draw.rounded_rectangle((60,151,1140,635),24,fill='#deedce')
draw.ellipse((725,177,1067,353),fill='#8dcadd')
for x,y in [(205,220),(274,302),(421,268),(870,510),(956,455),(797,548)]:
    disk(x,y,32,'#6da382')
for a,b in [((175,555),(575,555)),((575,555),(575,255))]:line(a,b,red,13)
for i in range(0,500,25):
    line((175+i*.8,555-i*.6),(175+(i+12)*.8,555-(i+12)*.6),blue,5)
for x,y,s in [(175,555,'A'),(575,555,'B'),(575,255,'C')]:
    disk(x,y,14,ink);text(x+42,y+32,s,33,ink,True)
text(895,255,'Rybník',33)
for i in range(5):
    x=125+i*100
    draw.rectangle((x,680,x+100,702),fill=ink if i%2==0 else paper,outline=ink,width=2)
for i in (0,1,3,5):text(125+100*i,735,str(i*100)+(' m' if i==5 else ''),25)
text(905,684,'Cesta A–B–C',28,red,True)
text(905,730,'Přímá vzdálenost A–C',28,blue,True)
save('plan')

start('Azimut měříme od severu','Po směru hodinových ručiček • celý kruh má 360°')
for i,s in enumerate('S SV V JV J JZ Z SZ'.split()):
    a=radians(i*45)
    point=lambda r:(600+sin(a)*r,448-cos(a)*r)
    line(point(0),point(215),red if i==1 else teal if i==5 else grid,9)
    text(*point(286),f'{s} {45*i}°',32,ink,True)
draw.arc((487,335,713,561),-90,-45,red,7)
disk(600,448,14,ink)
text(164,284,'Tam 45°',32,red,True)
text(1000,595,'Zpět 225°',32,teal,True)
save('azimut')
