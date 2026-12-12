import sys, json, subprocess, math, functools, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = sys.argv[1]; CFG = json.load(open(sys.argv[2])); OUT = sys.argv[3]
W, H, FPS = 1080, 1920, 30
DUR = CFG['duration']
Y=(255,224,38); M=(255,41,151); C=(41,198,244); P=(142,61,231); WH=(248,245,255); BG=(7,6,10)
F = lambda n: os.path.join(ROOT,'fonts',n)
LIL=F('lilita-one-latin-400-normal.69022212.ttf'); BAR=F('barlow-condensed-latin-800-italic.7abc4fd4.ttf'); DJ='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; BAR7=F('barlow-condensed-latin-700-normal.e9811009.ttf')
@functools.lru_cache(None)
def font(p,s): return ImageFont.truetype(p,s)
def clamp(x,a=0,b=1): return max(a,min(b,x))
def eo(x): x=clamp(x); return 1-(1-x)**3
def eb(x,s=1.9): x=clamp(x); x-=1; return x*x*((s+1)*x+s)+1
def ei(x): x=clamp(x); return x*x*x
@functools.lru_cache(None)
def text_layer(txt, fp, size, fill, stroke=0, sfill=(0,0,0), shadow=True, glow=None):
    f=font(fp,size); bb=f.getbbox(txt, stroke_width=stroke); pad=40
    w=bb[2]-bb[0]+pad*2; h=bb[3]-bb[1]+pad*2
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    o=(pad-bb[0],pad-bb[1])
    if shadow:
        sh=Image.new('RGBA',(w,h),(0,0,0,0)); ImageDraw.Draw(sh).text((o[0]+6,o[1]+8),txt,font=f,fill=(0,0,0,200),stroke_width=stroke,stroke_fill=(0,0,0,200))
        im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(6)))
    if glow:
        g=Image.new('RGBA',(w,h),(0,0,0,0)); ImageDraw.Draw(g).text(o,txt,font=f,fill=glow+(255,),stroke_width=stroke+6,stroke_fill=glow+(255,))
        im=Image.alpha_composite(im,g.filter(ImageFilter.GaussianBlur(18)))
    d=ImageDraw.Draw(im); d.text(o,txt,font=f,fill=fill,stroke_width=stroke,stroke_fill=sfill)
    return im
def place(fr, layer, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    if alpha<=0.01 or scale<=0.01: return
    L=layer
    if scale!=1.0: L=L.resize((max(1,int(L.width*scale)),max(1,int(L.height*scale))),Image.BICUBIC)
    if rot: L=L.rotate(rot,Image.BICUBIC,expand=True)
    if alpha<1: a=L.getchannel('A').point(lambda v:int(v*alpha)); L=L.copy(); L.putalpha(a)
    x0=int(cx-L.width/2); y0=int(cy-L.height/2)
    ax=max(0,-x0); ay=max(0,-y0); bx=min(L.width,W-x0); by=min(L.height,H-y0)
    if bx<=ax or by<=ay: return
    fr.alpha_composite(L.crop((ax,ay,bx,by)),(x0+ax,y0+ay))
@functools.lru_cache(None)
def pill(w,h,fill,r=None,border=None):
    im=Image.new('RGBA',(w+60,h+60),(0,0,0,0)); d=ImageDraw.Draw(im)
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((36,40,w+36,h+40),r or h//2,fill=(0,0,0,170))
    im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(10))); d=ImageDraw.Draw(im)
    d.rounded_rectangle((30,30,w+30,h+30),r or h//2,fill=fill,outline=border,width=6 if border else 0)
    return im
def chip(txt,fp,size,bg,fg,padx=44,pady=22,border=None):
    t=text_layer(txt,fp,size,fg,shadow=False); w=t.width-80+padx*2; h=t.height-80+pady*2
    base=pill(w,h,bg,border=border).copy(); base.alpha_composite(t,((base.width-t.width)//2,(base.height-t.height)//2)); return base
CHIP=functools.lru_cache(None)(chip)
# ---------- backgrounds ----------
class VideoBG:
    def __init__(s,path): s.p=subprocess.Popen(['ffmpeg','-v','error','-i',path,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE); s.last=None
    def next(s):
        b=s.p.stdout.read(W*H*3)
        if len(b)==W*H*3: s.last=Image.frombuffer('RGB',(W,H),b).convert('RGBA')
        return s.last.copy()
_img=functools.lru_cache(None)(lambda p: Image.open(os.path.join(ROOT,p)).convert('RGBA'))
def still_bg(spec,lt,d):
    fr=Image.new('RGBA',(W,H),BG+(255,)); dr=ImageDraw.Draw(fr)
    k=lt/max(d,0.1)
    # brand shards
    off=40*math.sin(lt*0.8)
    dr.polygon([(1080,180+off),(560,260+off),(640,900+off),(1080,980+off)],fill=M+(255,))
    dr.polygon([(0,1000-off),(420,960-off),(360,1400-off),(0,1440-off)],fill=C+(255,))
    dr.polygon([(300,1380-off),(520,1350-off),(500,1520-off),(280,1540-off)],fill=Y+(255,))
    im=_img(spec['img']); z=spec.get('z0',1.0)+(spec.get('z1',1.1)-spec.get('z0',1.0))*k
    tw=int(spec.get('w',820)*z); th=int(im.height*tw/im.width)
    L=im.resize((tw,th),Image.BICUBIC).rotate(spec.get('rot',0)*(1-k)+spec.get('rot1',0)*k,Image.BICUBIC,expand=True)
    cy=spec.get('cy',980)+spec.get('dy',0)*k
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.paste((0,0,0,200),(W//2-L.width//2+20,int(cy-L.height/2)+30),L)
    fr.alpha_composite(sh.filter(ImageFilter.GaussianBlur(25))); fr.paste(L,(W//2-L.width//2,int(cy-L.height/2)),L)
    return fr
GRAD=None
def grad():
    global GRAD
    if GRAD is None:
        a=np.zeros((H,W),np.float32); y=np.arange(H)[:,None]
        a+= np.clip((560-y)/560,0,1)**1.4*190; a+=np.clip((y-1250)/670,0,1)**1.3*215
        g=np.zeros((H,W,4),np.uint8); g[...,3]=np.clip(a,0,255).astype(np.uint8); GRAD=Image.fromarray(g,'RGBA')
    return GRAD
# ---------- overlay scenes ----------
def S_hook(fr,lt):
    s=eb(lt/0.35,2.6)*1.0; sc=3.2-2.2*s if lt<0.35 else 1.0+0.03*math.sin(lt*6)
    shake=(12*math.sin(lt*90)*max(0,1-lt/0.4)) if lt>0.3 else 0
    place(fr,text_layer('ONLY',BAR,96,WH,stroke=4),540+shake,260,eb(lt/0.25),alpha=clamp(lt/0.1))
    place(fr,text_layer('16',LIL,360,Y,stroke=10,glow=Y),540+shake,460,sc,rot=-4,alpha=clamp(lt/0.08))
    place(fr,text_layer('PACKS LEFT',LIL,120,WH,stroke=8),540-shake,680,eb((lt-0.3)/0.3),rot=-2)
    if lt>2.1:
        k=eo((lt-2.1)/0.35); place(fr,CHIP('EVERY PACK = GUARANTEED HIT',BAR,76,M,WH,border=WH),540+(1-k)*-1100,830,1.0,rot=-3)
    if lt>0.5:
        k=eb((lt-0.5)/0.3); place(fr,CHIP('DROP 01 · LIMITED',BAR,48,Y,BG),540,140,k)
def S_brand(fr,lt):
    wm=_wm(); k=eb(lt/0.45,1.6)
    place(fr,wm,540,330,0.2+0.8*k,rot=(1-k)*-12,alpha=clamp(lt/0.15))
    if lt>0.6: place(fr,CHIP('DROP 01',LIL,70,C,BG),540,580,eb((lt-0.6)/0.3),rot=-3)
    if lt>0.85: place(fr,text_layer('by Kollectozam',BAR,72,WH,stroke=3),540,700,eb((lt-0.85)/0.3))
@functools.lru_cache(None)
def _wm():
    im=_img('assets/kzvlt-wordmark.webp'); w=820; return im.resize((w,int(im.height*w/im.width)),Image.LANCZOS)
def S_inside(fr,lt):
    place(fr,text_layer('INSIDE EVERY PACK',BAR,90,WH,stroke=4),540,210,eb(lt/0.3),alpha=clamp(lt/0.15))
    a=1.0
    if lt>1.0: place(fr,CHIP('1 × EX / RR',LIL,92,C,BG,border=WH),540,380,eb((lt-1.0)/0.3),rot=-3)
    if lt>2.1: place(fr,text_layer('+',LIL,140,Y,stroke=6),540,520,eb((lt-2.1)/0.25))
    if lt>2.6:
        sc=eb((lt-2.6)/0.35)*(1+0.04*math.sin((lt-2.6)*8))
        place(fr,CHIP('1 × GUARANTEED HIT',LIL,92,Y,BG,border=WH),540,670,sc,rot=2)
def S_tag(fr,lt):
    fl=max(0,1-lt/0.15)
    if fl>0: fr.alpha_composite(Image.new('RGBA',(W,H),(255,255,255,int(200*fl))))
    sh=(14*math.sin(lt*80)*max(0,1-(lt-0.9)/0.35)) if lt>0.9 else 0
    place(fr,text_layer('SEKALI RIP,',LIL,170,WH,stroke=10,glow=M),540+(1-eo(lt/0.3))*900+sh,320,1,rot=-5)
    if lt>0.85: place(fr,text_layer('CONFIRM HIT!',LIL,170,Y,stroke=10,glow=Y),540-sh,520,3-2*eb((lt-0.85)/0.25,2.4),rot=-5,alpha=clamp((lt-0.85)/0.08))
def S_rip(fr,lt):
    place(fr,CHIP('DIGITAL RIP',LIL,84,P,WH,border=C),540,260,eb(lt/0.3),rot=-3)
    if lt>0.7:
        k=eo((lt-0.7)/0.3); place(fr,text_layer('▼',DJ,90,Y,stroke=0),540,410+12*math.sin(lt*7),k)
    if lt>1.3: place(fr,CHIP('REAL CARDS IN HAND',LIL,84,Y,BG,border=WH),540,560,eb((lt-1.3)/0.3),rot=2)
def S_price(fr,lt):
    k=eb(lt/0.35,2.2); place(fr,CHIP('BND 10',LIL,130,Y,BG,border=WH),360,250,k,rot=-6)
    place(fr,text_layer('PER PACK',BAR,70,WH,stroke=3),760,255,eb((lt-0.2)/0.3))
    if lt>1.2:
        # 24 slot grid, 8 sold
        gx,gy=6,4; cw,ch=118,150; ox=540-(gx*cw+(gx-1)*16)/2; oy=420
        sold=CFG.get("sold_idx",[6,7,8,10,14,17,18,22])
        cnt=0
        for i in range(24):
            ap=eb((lt-1.2-i*0.025)/0.25)
            if ap<=0: continue
            col=i%gx; row=i//gx; x=ox+col*(cw+16)+cw/2; y=oy+row*(ch+16)+ch/2
            j=sold.index(i) if i in sold else -1
            gone= j>=0 and lt>2.1+j*0.22
            if gone: cnt+=1
            t=CHIP(f'P{i+1:02d}',BAR,40,(53,42,72) if gone else C,(120,110,140) if gone else BG,padx=20,pady=40)
            place(fr,t,x,y,ap*(0.9 if gone else 1.0))
            if gone: place(fr,text_layer('✕',DJ,110,M,stroke=4,shadow=False),x,y,eb((lt-2.1-j*0.22)/0.15,3))
        left=24-cnt
        sc=1.0 if lt<4.0 else 1+0.25*max(0,1-(lt-4.0)/0.3)
        place(fr,text_layer(f'{left} LEFT',LIL,150,Y if left==16 else WH,stroke=8,glow=M if left==16 else None),540,1170,sc*eb((lt-1.2)/0.3),rot=-3)
def S_cta(fr,lt):
    k=eo(lt/0.5); ph=_phone()
    place(fr,ph,540,840+(1-k)*1200,1.0,rot=(1-k)*8)
    if lt>1.0:
        p=1+0.05*math.sin((lt-1.0)*7); place(fr,CHIP('KZVLT.COM  →',LIL,110,Y,BG,border=WH),540,190,eb((lt-1.0)/0.35)*p,rot=-3)
    if lt>1.6: place(fr,CHIP('ONLY 16 PACKS LEFT',BAR,60,M,WH),540,1400,eb((lt-1.6)/0.3),rot=2)
@functools.lru_cache(None)
def _phone():
    s=_img('site/home.png').crop((0,0,860,1500)); w=560; s=s.resize((w,int(s.height*w/s.width)),Image.LANCZOS)
    pad=22; im=Image.new('RGBA',(w+pad*2+60,s.height+pad*2+60),(0,0,0,0))
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((40,46,w+pad*2+30,s.height+pad*2+36),60,fill=(0,0,0,220)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    d=ImageDraw.Draw(im); d.rounded_rectangle((30,30,30+w+pad*2,30+s.height+pad*2),60,fill=(20,18,26),outline=(90,80,110),width=4)
    m=Image.new('L',s.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,s.width,s.height),40,fill=255); im.paste(s,(30+pad,30+pad),m); return im
SCN={'hook':S_hook,'brand':S_brand,'inside':S_inside,'tag':S_tag,'rip':S_rip,'price':S_price,'cta':S_cta}
# ---------- captions ----------
CAPS=[]
for c in CFG['captions']:
    words=c['text'].split(); n=len(words); chunks=[]; i=0
    while i<n: chunks.append(words[i:i+3]); i+=3
    tot=sum(len(' '.join(x)) for x in chunks); t0=c['start']
    for ch in chunks:
        d=c['dur']*len(' '.join(ch))/tot; CAPS.append((t0,t0+d,ch)); t0+=d
HL=set(w.lower() for w in CFG.get('highlight',[]))
def caption(fr,t):
    for a,b,ch in CAPS:
        if a<=t<b:
            lt=t-a; sc=eb(lt/0.12,2.0)
            # build line word by word with highlight
            layers=[text_layer(w.upper(),BAR,92,Y if w.lower().strip('.,!?') in HL else WH,stroke=7) for w in ch]
            tw=sum(l.width-80 for l in layers)+22*(len(layers)-1)
            line=Image.new('RGBA',(tw+80,max(l.height for l in layers)),(0,0,0,0)); x=0
            for l in layers: line.alpha_composite(l,(x,(line.height-l.height)//2)); x+=l.width-80+22
            place(fr,line,540,CFG.get('caption_y',1530),0.85+0.15*sc); return
# ---------- main ----------
ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
scenes=CFG['scenes']; vids={}
for f in range(int(DUR*FPS)):
    t=f/FPS
    sc=next(s for s in scenes if s['start']<=t<s['end']) if t<scenes[-1]['end'] else scenes[-1]
    lt=t-sc['start']; d=sc['end']-sc['start']; bgs=sc['bg']
    if bgs['type']=='video':
        if sc['name'] not in vids: vids[sc['name']]=VideoBG(os.path.join(ROOT,bgs['path']))
        fr=vids[sc['name']].next()
        z=bgs.get('z0',1.0)+(bgs.get('z1',1.0)-bgs.get('z0',1.0))*eo(lt/d) if bgs.get('ease') else bgs.get('z0',1.0)+(bgs.get('z1',1.0)-bgs.get('z0',1.0))*(lt/d)
        if lt<0.25 and bgs.get('punch'): z*=1+bgs['punch']*(1-eo(lt/0.25))
        if z!=1.0:
            ax,ay=bgs.get('ax',0.5),bgs.get('ay',0.5); cw,chh=W/z,H/z; x0=(W-cw)*ax; y0=(H-chh)*ay
            fr=fr.crop((int(x0),int(y0),int(x0+cw),int(y0+chh))).resize((W,H),Image.BICUBIC)
        if bgs.get('blur'): fr=fr.filter(ImageFilter.GaussianBlur(bgs['blur']))
        if bgs.get('dim'): fr.alpha_composite(Image.new('RGBA',(W,H),(7,6,10,int(255*bgs['dim']))))
    else: fr=still_bg(bgs,lt,d)
    fr.alpha_composite(grad())
    # transition flash/zoom-in from previous scene
    SCN[sc['name']](fr,lt)
    caption(fr,t)
    if lt<0.12 and sc is not scenes[0]:
        fr.alpha_composite(Image.new('RGBA',(W,H),(255,255,255,int(150*(1-lt/0.12)))))
    if t>DUR-0.4: fr.alpha_composite(Image.new('RGBA',(W,H),(0,0,0,int(255*clamp((t-(DUR-0.4))/0.4)))))
    ff.stdin.write(fr.convert('RGB').tobytes())
    if f%60==0: print('frame',f,flush=True)
ff.stdin.close(); ff.wait()
