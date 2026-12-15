# Replaces the title and the bottom line of the mission card; keeps the portrait and the "+heart" line.
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
TITLE='TAKE LUCIA TO MARBELLA'
LINE3='And take her to NLU 2027.'
src=np.array(Image.open('reference.png').convert('RGB'))
L=src.mean(2)
clean=src.astype(np.float32).copy()
rng=np.random.default_rng(5)
for (y0,y1,x0,x1) in [(608,720,285,1150),(898,982,52,1154)]:   # title row, bottom line
    top=src[y0-3:y0,x0:x1].astype(np.float32).mean(0); bot=src[y1:y1+3,x0:x1].astype(np.float32).mean(0)
    t=np.linspace(0,1,y1-y0)[:,None,None]
    clean[y0:y1,x0:x1]=top*(1-t)+bot*t+rng.normal(0,1.6,(y1-y0,x1-x0,1))
clean=clean.clip(0,255).astype(np.uint8)
img=Image.fromarray(clean); d=ImageDraw.Draw(img)
def fit(path,cap,text,maxw):
    s=200; f=ImageFont.truetype(path,s); c=f.getbbox('H')[3]-f.getbbox('H')[1]
    s=round(s*cap/c); f=ImageFont.truetype(path,s)
    while f.getlength(text)>maxw: s-=1; f=ImageFont.truetype(path,s)
    return f
# title: condensed bold caps, left-aligned where the old one started, cap height 78 px
ft=fit('../assets/oswald-latin-700-normal.ttf',78,TITLE,1130-302)
top=ft.getbbox('H')[1]; cap=ft.getbbox('H')[3]-top
d.text((302-ft.getbbox(TITLE)[0],624-top+(78-cap)//2),TITLE,font=ft,fill=(250,250,250))
# bottom line: bold sans, cap height 38 px, centred on the old line
f3=fit('../assets/inter-latin-700-normal.ttf',38,LINE3,1131-87)
w=f3.getlength(LINE3); t3=f3.getbbox('A')[1]
d.text((609-w/2,914-t3),LINE3,font=f3,fill=(250,250,250))
img.save('NLU_lucia_marbella_3x4.jpg',quality=100,subsampling=0)
img.crop((0,50,1200,1550)).resize((1080,1350),Image.LANCZOS).save('NLU_lucia_marbella_feed.jpg',quality=100,subsampling=0)
print(ft.size, f3.size)
