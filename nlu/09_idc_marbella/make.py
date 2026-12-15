# Recreates the justified "Idc I just wanna go back to Morocco dude" meme treatment with new copy.
# Layout is fitted to reference.png (735 px wide): justified lines, condensed sans, gaussian blur.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys
F='/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'
LINES=['Idc I just wanna','go back to','Marbella dude']
P=dict(size=106, sx=0.86, lead=113, blur=2.6, x0=44, x1=690, top=220, stroke=0.7)
REF_W=735; REF_H=731; BLOCK_REF=522-215
def make(W,H,out=None,lines=None,p=None,k=3,center=True):
    p=p or P; lines=lines or LINES; s=W/REF_W
    big=Image.new('L',(W*k,H*k),0)
    f=ImageFont.truetype(F,round(p['size']*s*k))
    top=((p['top']+BLOCK_REF/2)/REF_H*H - BLOCK_REF*s/2) if center else p['top']*s
    asc=f.getbbox('I')[1]
    X0=p['x0']*s*k; X1=p['x1']*s*k
    for i,line in enumerate(lines):
        words=line.split(' ')
        widths=[f.getlength(w)*p['sx'] for w in words]
        gap=(X1-X0-sum(widths))/(len(words)-1) if len(words)>1 else 0
        x=X0; y=round(top*s*0+top*k)-asc+round(i*p['lead']*s*k)
        for w,wd in zip(words,widths):
            h=int(p['size']*s*k*1.5); tw=int(f.getlength(w))+20
            tmp=Image.new('L',(tw,h),0)
            ImageDraw.Draw(tmp).text((0,0),w,font=f,fill=255,stroke_width=round(p['stroke']*s*k),stroke_fill=255)
            tmp=tmp.resize((max(1,int(tw*p['sx'])),h),Image.LANCZOS)
            big.paste(255,(round(x),y),tmp)
            x+=wd+gap
    im=Image.eval(big.resize((W,H),Image.LANCZOS),lambda v:255-v).filter(ImageFilter.GaussianBlur(p['blur']*s))
    if out: im.convert('RGB').save(out,quality=100,subsampling=0)
    return im
if __name__=='__main__':
    for name,(W,H) in {'square':(2160,2160),'feed':(2160,2700),'stories':(2160,3840)}.items():
        make(W,H,f'NLU_idc_marbella_{name}.jpg')
