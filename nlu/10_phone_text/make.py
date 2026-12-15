# Replaces the message on the phone screen (reference.png) with new copy.
# Erases the old text by inpainting, then renders the new text in a pixel font with the
# same angle, skew, size, colour, softness and grain as the original.
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
LINES=['Yooo, I heard NLU','is taking it back','this summer 2027,','lets roll']
FONT='../assets/VT323-Regular.ttf'
P0=(147.0, 93.0)          # top-left of first glyph (cap top), reference px
U=(0.983, 0.182)          # text direction per px (about 10.5 deg)
V=(-0.327, 0.982)         # line-to-line direction per px (includes slight skew)
LINE=27.5; CAP=18.0; ADV=16.7; SOFT=0.8; THIN=3
INK=np.array([62,100,150],np.float32)   # blue LCD ink, between the old text and the BACK/REPLY labels
rng=np.random.default_rng(7)

src=np.array(Image.open('reference.png').convert('RGB')).astype(np.float32)
H,W,_=src.shape
lum=src.mean(2)
yy,xx=np.mgrid[0:H,0:W]
bezel=70+(xx-230)*0.137+6                      # screen top edge (dark bezel above this line)
region=(xx>125)&(xx<495)&(yy>78)&(yy<190)&(yy>bezel)
old=(region&(lum<200)).astype(np.uint8)*255
old=cv2.dilate(old,np.ones((5,5),np.uint8))
clean=cv2.inpaint(src.astype(np.uint8),old,6,cv2.INPAINT_TELEA).astype(np.float32)
patch=src[240:300,200:280]; grain=patch.std((0,1))
m=old>0
clean[m]+=rng.normal(0,1,(m.sum(),1))*grain

# text colour: darkest third of the old text pixels
ink=INK

# render text in text-space at 4x, then map with the affine onto the image
k=4
size=CAP*k/0.56; f=ImageFont.truetype(FONT,round(size)); sx=ADV*k/f.getlength('a')
tw=int(max(len(l) for l in LINES)*ADV*k+40); th=int((len(LINES)+1)*LINE*k)
ts=Image.new('L',(tw,th),0)
for i,l in enumerate(LINES):
    t=Image.new('L',(tw,int(size*1.3)),0); d=ImageDraw.Draw(t)
    for j,ch in enumerate(l):   # monospace cells of ADV px, glyphs keep their natural width
        d.text((round(j*ADV*k),-round(0.24*size)),ch,font=f,fill=255)
    ts.paste(t,(0,round(i*LINE*k)))
ts=ts.filter(ImageFilter.MinFilter(THIN)) if THIN>1 else ts
A=np.array([[U[0],V[0]],[U[1],V[1]]]); Ai=np.linalg.inv(A)
# output (x,y) at 4x -> text space (u,v) at 4x
off=-Ai@np.array([P0[0]*k,P0[1]*k])
alpha=ts.transform((W*k,H*k),Image.AFFINE,(Ai[0,0],Ai[0,1],off[0],Ai[1,0],Ai[1,1],off[1]),resample=Image.BILINEAR)
alpha=alpha.resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(SOFT))
a=(np.array(alpha).astype(np.float32)/255)[...,None]
out=clean*(1-a)+ink*a
out[a[...,0]>0.05]+=rng.normal(0,1,((a[...,0]>0.05).sum(),1))*grain*0.8
# remove the Gemini sparkle in the bottom-right corner (greyish, low-saturation blob on dark blue)
box=np.zeros((H,W),bool); box[464:504,464:504]=True
o8=out.clip(0,255).astype(np.uint8)
sat=o8.max(2).astype(int)-o8.min(2).astype(int)
wm=(box&(o8.mean(2)>90)&(sat<70)).astype(np.uint8)*255
wm=cv2.dilate(wm,np.ones((5,5),np.uint8))
out=cv2.inpaint(o8,wm,5,cv2.INPAINT_TELEA).astype(np.float32)
dark=src[440:470,470:505]; wmask=wm>0
out[wmask]+=rng.normal(0,1,(wmask.sum(),1))*dark.std((0,1))*0.9
img=Image.fromarray(out.clip(0,255).astype(np.uint8))
img.save('NLU_phone_512.png')
img.save('NLU_phone_512.jpg',quality=100,subsampling=0)
print('ink',ink,'grain',grain)
