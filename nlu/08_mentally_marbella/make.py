# Recreates the "Mentally in Morocco" meme treatment with new copy.
# Fitted to reference.png: Liberation Sans Regular, condensed to 86 %, size 148, leading 156,
# left margin 89, gaussian blur 2.6 (all in reference pixels, width 736).
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys
F='/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'
LINES=['Mentally in','Marbella']
REF_W=736; SIZE=148; SX=0.86; LEAD=156; X0=89; BLUR=2.6; STROKE=float(sys.argv[1]) if len(sys.argv)>1 else 0.7
TOP_REF=226; BLOCK_REF=493-226; H_REF=755
def make(W,H,out):
    s=W/REF_W; k=3
    big=Image.new('L',(W*k,H*k),255)
    f=ImageFont.truetype(F,round(SIZE*s*k))
    top=round(((TOP_REF+BLOCK_REF/2)/H_REF)*H - BLOCK_REF*s/2)   # same relative vertical position as reference
    asc_off=None
    for i,t in enumerate(LINES):
        w=int(f.getlength(t))+50; h=int(SIZE*s*k*1.4)
        tmp=Image.new('L',(w,h),0)
        ImageDraw.Draw(tmp).text((0,0),t,font=f,fill=255,stroke_width=round(STROKE*s*k),stroke_fill=255)
        bb=tmp.getbbox()
        if asc_off is None: asc_off=bb[1]
        tmp=tmp.resize((int(w*SX),h),Image.LANCZOS)
        big.paste(0,(round(X0*s*k)-int(bb[0]*SX),round(top*k)-asc_off+round(i*LEAD*s*k)),tmp)
    im=big.resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(BLUR*s))
    im.convert('RGB').save(out,quality=100,subsampling=0)
if __name__=='__main__':
    for name,(W,H) in {'square':(2160,2160),'feed':(2160,2700),'stories':(2160,3840)}.items():
        make(W,H,f'NLU_mentally_marbella_{name}.jpg')
