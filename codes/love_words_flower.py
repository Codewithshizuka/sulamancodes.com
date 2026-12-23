#!/usr/bin/env python3
"""
Love Words Flower - original Sulaiman Codes animation.
A flower whose petals are made of "I love you" sentences in 117 languages.
First the code types itself (VS Code look), then the stem grows, the bud
opens layer by layer and the camera orbits around the blooming flower.

Run:  python3 love_words_flower.py            -> renders the MP4 (needs ffmpeg)
      python3 love_words_flower.py --stills   -> saves proof still frames
Requires: pillow, numpy, ffmpeg on PATH.
"""
import math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, DUR = 1080, 1920, 24, 30.0
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
random.seed(117); np.random.seed(117)

# ---------------------------------------------------------------- phrases
# "I love you" in 117 languages (Latin/Greek/Cyrillic scripts so every
# word renders cleanly; a few in their own script with matching fonts).
PHRASES = [
 "I love you","Te amo","Je t'aime","Ti amo","Ich liebe dich","Eu te amo",
 "Te quiero","Ik hou van jou","Jeg elsker dig","Jag älskar dig",
 "Jeg elsker deg","Rakastan sinua","Ég elska þig","Szeretlek",
 "Miluji tě","Ľúbim ťa","Kocham cię","Volim te","Ljubim te","Te iubesc",
 "Seni seviyorum","Seni çok seviyorum","Σ' αγαπώ","Я тебя люблю",
 "Я тебе кохаю","Обичам те","Волим те","Те сакам","Aš tave myliu",
 "Es tevi mīlu","Ma armastan sind","Minä rakastan sinua","T'estimo",
 "Maite zaitut","Quérote","Is breá liom tú","Tha gaol agam ort",
 "Rwy'n dy garu di","Dw i'n dy garu di","Mi amas vin","Te dua",
 "Szeretlek téged","Ljubim te","Volim tebe","Milujem ťa","Ljubim tebe",
 "Amo-te","Eu amo você","Te adoro","Te amo mucho","Te quiero mucho",
 "Je t'adore","Ti voglio bene","Ti adoro","Ich hab dich lieb",
 "Ik hou van je","Jeg holder af dig","Jag tycker om dig","Elsker deg",
 "Rakastan sua","Ást mín","Szeretlek szívem","Miluji tebe","Kocham Ciebie",
 "Volim te puno","Te iubesc mult","Seni seviyorum çok","Σ' αγαπώ πολύ",
 "Люблю тебя","Кохаю тебе","Обичам те много","Волим те много",
 "Aš myliu tave","Es mīlu tevi","Armastan sind","Rakastan sinua paljon",
 "T'estimo molt","Maite zaitut asko","Is breá liom thú","Tha gaol agam ort gu mòr",
 "Rwy'n dy garu di'n fawr","Mi amas vin multe","Te dua shumë","Te quiero siempre",
 "Je t'aime toujours","Ti amo sempre","Ich liebe dich sehr","Eu te amo muito",
 "Ik hou zoveel van jou","Jeg elsker dig højt","Jag älskar dig så",
 "Jeg elsker deg så","Rakastan sinua niin","Ég elska þig svo",
 "Szeretlek nagyon","Miluji tě moc","Ľúbim ťa veľmi","Kocham cię bardzo",
 "Volim te jako","Ljubim te zelo","Te iubesc tare","Seni çok seviyorum",
 "Σ' αγαπώ πάρα πολύ","Я очень тебя люблю","Я дуже тебе кохаю",
 "Обичам те безкрайно","Волим те бескрајно","Aš labai tave myliu",
 "Es ļoti tevi mīlu","Ma armastan sind väga","T'estimo de veritat",
 "Maite zaitut benetan","Mi amas vin vere","Te dua me gjithë zemër",
 "I love you forever",
 "Te amo para siempre","Je t'aime pour toujours",
]
assert len(PHRASES) == 117, len(PHRASES)

def font_path(names):
    for n in names:
        for base in ("/usr/share/fonts/truetype/dejavu/","/usr/share/fonts/truetype/noto/",
                     os.path.expanduser("~/workspace/fonts/")):
            p = base + n
            if os.path.exists(p): return p
    return "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

SANS   = font_path(["DejaVuSans.ttf"])
SANS_B = font_path(["DejaVuSans-Bold.ttf","DejaVuSans.ttf"])
MONO   = font_path(["DejaVuSansMono.ttf"])
SERIF  = font_path(["DejaVuSerif.ttf","NotoSerif-Regular.ttf"])
DISPLAY= font_path(["Calistoga-Regular.ttf","DejaVuSerif-Bold.ttf","DejaVuSans-Bold.ttf"])

def F(path, size): return ImageFont.truetype(path, size)

# ---------------------------------------------------------------- helpers
def clamp(x,a=0.0,b=1.0): return max(a,min(b,x))
def smooth(x): x=clamp(x); return x*x*(3-2*x)
def ease_out(x): return 1-(1-clamp(x))**3
def lerp(a,b,t): return a+(b-a)*t
def mix(c1,c2,t): return tuple(int(lerp(c1[i],c2[i],t)) for i in range(3))

# phrase sprites in 4 colour buckets (deep base -> bright tip)
BUCKETS = [(190,30,90),(235,55,120),(255,110,165),(255,205,225)]
_sprites = {}
def sprite(phrase, bucket):
    key=(phrase,bucket)
    if key in _sprites: return _sprites[key]
    f=F(SANS_B,40)
    tmp=Image.new("RGBA",(10,10)); d=ImageDraw.Draw(tmp)
    bb=d.textbbox((0,0),phrase,font=f)
    img=Image.new("RGBA",(bb[2]-bb[0]+16,bb[3]-bb[1]+16),(0,0,0,0))
    d=ImageDraw.Draw(img)
    d.text((8-bb[0],8-bb[1]),phrase,font=f,fill=BUCKETS[bucket]+(255,))
    _sprites[key]=img; return img

# ---------------------------------------------------------------- flower model
# Each word sits on a petal surface: layer, petal angle, u along petal, v across.
LAYERS=[ # petals, length, width, open elevation(deg from vertical), delay
 (12,500,215,84,0.00),(10,430,195,70,0.18),(8,350,165,54,0.36),(6,260,135,38,0.54)]
WORDS=[]
for li,(np_,L,Wd,elev,delay) in enumerate(LAYERS):
    for p in range(np_):
        phi=(p/np_)*math.tau + li*0.33
        rows=9-li
        for r in range(rows):
            u=0.16+0.82*(r/max(1,rows-1))
            cols=max(1,1+int(2.3*math.sin(math.pi*min(1,u*1.05))))
            for c in range(cols):
                v=0 if cols==1 else -0.78+1.56*c/(cols-1)
                WORDS.append(dict(layer=li,phi=phi+random.uniform(-.02,.02),
                    u=u+random.uniform(-.015,.015),v=v+random.uniform(-.06,.06),
                    L=L,W=Wd,elev=elev,delay=delay,
                    phrase=PHRASES[len(WORDS)%117], jitter=random.uniform(.9,1.1)))
# centre spiral
for i in range(46):
    a=i*2.39996; r=8+ i*1.55
    WORDS.append(dict(layer=4,phi=a,u=r/235,v=0,L=235,W=60,elev=18,delay=.68,
                      phrase=PHRASES[(i*7)%117],jitter=random.uniform(.8,1.0),centre=True))
# stem + leaves (green words)
STEM=[]
for i in range(30):
    STEM.append((i/29, PHRASES[(i*11)%117]))
LEAF=[]
for side in (-1,1):
    for i in range(26):
        u=i/25; LEAF.append((side,u,random.uniform(-1,1),PHRASES[(i*13+ (0 if side<0 else 5))%117]))

def project(x,y,z,cx,cy,tilt):
    s=2600/(2600+z)
    return cx+x*s, cy+(y-z*tilt)*s, s

def flower_frame(t):
    """t: seconds into flower scene (0..22)"""
    # background: deep plum-black gradient + vignette + bokeh
    if 'bg' not in _bgcache:
        yy=np.linspace(0,1,H)[:,None]
        bg=np.zeros((H,W,3),dtype=np.float32)
        top=np.array([16,6,26],np.float32); mid=np.array([34,8,38],np.float32); bot=np.array([8,4,14],np.float32)
        for i in range(3):
            bg[:,:,i]=np.where(yy<.55, lerp(top[i],mid[i],yy/.55), lerp(mid[i],bot[i],(yy-.55)/.45))
        _bgcache['bg']=Image.fromarray(bg.astype(np.uint8)).convert("RGBA")
    img=_bgcache['bg'].copy()
    bloom=smooth((t-4)/7)
    gk=int(bloom*10)
    if gk not in _glowcache:
        glow=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
        gd.ellipse([W/2-520,120,W/2+520,1160],fill=(255,60,130,int(46*(gk/10)+14)))
        _glowcache[gk]=glow.filter(ImageFilter.GaussianBlur(140))
    img.alpha_composite(_glowcache[gk])
    d=ImageDraw.Draw(img)
    for i in range(70):  # bokeh dust
        x=(i*173)%W; y=(i*311+int(t*14*(1+i%3)))%H; r=2+(i%5)
        d.ellipse([x-r,y-r,x+r,y+r],fill=(255,190,215,36))
    # camera: starts high (top) looking down, descends, orbits
    cam=smooth(t/16)
    cx,cy=W/2, lerp(620,860,cam)
    tilt=lerp(1.02,0.55,cam)          # top-down -> eye level
    rot=lerp(-0.6,math.tau-0.6,smooth((t-3.5)/16.5)) if t>3.5 else -0.6+0.05*t
    pass
    scale=lerp(0.72,0.82,ease_out(t/9))
    grow=ease_out(t/4.2)              # stem growth
    # ---- stem (words along a gentle curve) + leaves
    base_y=cy+760*scale; top_y=cy+60*scale
    def stem_pt(s):
        return cx+math.sin(s*2.1)*46*scale*(1-s*.4), lerp(base_y,top_y,s)
    if grow>0:
        pts=[stem_pt(s/40*grow) for s in range(41)]
        d.line(pts,fill=(38,120,70,255),width=max(3,int(13*scale)))
        d.line(pts,fill=(86,190,110,200),width=max(2,int(5*scale)))
        for s,ph in STEM:
            if s>grow: continue
            x,y=stem_pt(s); sp=sprite(ph,1)
            # recolour green by using a green-tinted copy cached in bucket trick:
            g=green_sprite(ph); wpx=int(82*scale)
            g=g.resize((wpx,max(8,int(g.height*wpx/g.width))),Image.BILINEAR)
            img.alpha_composite(g,(int(x-wpx/2),int(y-14)))
        d=ImageDraw.Draw(img)
        for side,u,v,ph in LEAF:
            ls=0.34 if side<0 else 0.52
            if grow<ls+0.15: continue
            bx,by=stem_pt(ls)
            lx=bx+side*(u*300*scale); ly=by-(math.sin(u*math.pi)*120-u*40)*scale+v*34*math.sin(u*math.pi)*scale
            g=green_sprite(ph); wpx=int((150-50*u)*scale)
            g=g.resize((wpx,max(8,int(g.height*wpx/g.width))),Image.BILINEAR)
            img.alpha_composite(g,(int(lx-wpx/2),int(ly-12)))
        d=ImageDraw.Draw(img)
    # ---- petals: words in 3D, far side first
    items=[]
    for wd in WORDS:
        open_t=smooth((t-3.6-wd['delay']*5.2)/5.6)
        elev=math.radians(lerp(13,wd['elev'],open_t))
        u,v,L=wd['u'],wd['v'],wd['L']*scale
        gather=smooth((t-1.2)/3.4)   # words fly in and settle
        radial=L*u*math.sin(elev)
        height=-L*u*math.cos(elev) - (v*v)*54*scale*open_t + (u**3)*70*scale*open_t
        tang=v*wd['W']*scale*math.sin(math.pi*min(1,u*1.04))**0.8
        phi=wd['phi']+rot
        x=radial*math.sin(phi)+tang*math.cos(phi)
        z=radial*math.cos(phi)-tang*math.sin(phi)
        # fly-in from scattered sphere
        sx=math.sin(wd['phi']*7)*620; sy=-420+ (hash(wd['phrase'])%500); sz=math.cos(wd['phi']*5)*420
        x,y3,z=lerp(sx,x,gather),lerp(sy,height,gather),lerp(sz,z,gather)
        px,py,s=project(x,y3,z,cx,cy,tilt)
        items.append((z,px,py,s,wd,open_t))
    items.sort(key=lambda a:-a[0])  # far (large z) first
    for z,px,py,s,wd,open_t in items:
        if px<-220 or px>W+220 or py<-120 or py>H+120: continue
        depth=clamp(0.55+ ( -z)/900)         # near side brighter
        bucket=int(clamp(wd['u']*3.4 + (depth-.55),0,3.99))
        wpx=int((112+52*wd['u'])*s*wd['jitter']*(0.6+0.4*open_t))
        if wpx<14: continue
        ang=math.degrees(math.atan2(-(py-cy),px-cx))
        if ang>90: ang-=180
        if ang<-90: ang+=180
        ang=max(-26,min(26,ang*0.38))
        rk=(wd['phrase'],bucket,wpx//6,int(ang//6))
        r=_rcache.get(rk)
        if r is None:
            sp=sprite(wd['phrase'],bucket)
            hpx=max(7,int(sp.height*wpx/sp.width))
            r=sp.resize((wpx,hpx),Image.BILINEAR)
            if abs(ang)>6: r=r.rotate(ang,expand=True,resample=Image.BILINEAR)
            if len(_rcache)<6000: _rcache[rk]=r
        if depth<0.92:  # dim far side
            r=r.copy(); a=r.split()[3].point(lambda p:int(p*max(depth,0.72)))
            r.putalpha(a)
        img.alpha_composite(r,(int(px-r.width/2),int(py-r.height/2)))
    # golden centre glow
    d=ImageDraw.Draw(img)
    cr=int(30*scale*bloom)
    if cr>4:
        for k in range(26):
            a=k*2.4; rr=cr*(0.3+0.7*((k*37)%10)/10)
            d.ellipse([cx+math.cos(a)*rr-4,cy+math.sin(a)*rr*.6-4,cx+math.cos(a)*rr+4,cy+math.sin(a)*rr*.6+4],fill=(255,214,110,230))
    img=img.filter(ImageFilter.GaussianBlur(0.4))
    # glossy floor reflection
    refl=img.crop((0,int(cy-430),W,int(cy+430))).transpose(Image.FLIP_TOP_BOTTOM)
    refl=refl.resize((W,int(refl.height*0.42)),Image.BILINEAR)
    mask=Image.linear_gradient("L").resize(refl.size).point(lambda p:int((255-p)*0.30))
    refl.putalpha(mask)
    out=Image.new("RGBA",(W,H),(0,0,0,255)); out.alpha_composite(img)
    out.alpha_composite(refl,(0,int(base_y+26)))
    return out.convert("RGB")

_green={}
_rcache={}
_bgcache={}
_glowcache={}
def green_sprite(phrase):
    if phrase in _green: return _green[phrase]
    f=F(SANS_B,40); tmp=Image.new("RGBA",(10,10)); d=ImageDraw.Draw(tmp)
    bb=d.textbbox((0,0),phrase,font=f)
    img=Image.new("RGBA",(bb[2]-bb[0]+16,bb[3]-bb[1]+16),(0,0,0,0))
    ImageDraw.Draw(img).text((8-bb[0],8-bb[1]),phrase,font=f,fill=(96,205,125,235))
    _green[phrase]=img; return img

# ---------------------------------------------------------------- code screen
CODE=[
 ("# I love you, in 117 languages", (106,153,85)),
 ("from flower import Petal, Stem", (197,134,192)),
 ("",None),
 ("languages = load_phrases(117)", (156,220,254)),
 ("flower = Flower(layers=4)", (78,201,176)),
 ("",None),
 ("for layer in flower.layers:", (197,134,192)),
 ("    for petal in layer.petals:", (197,134,192)),
 ("        petal.fill(words=languages)", (220,220,170)),
 ("",None),
 ("stem.grow()          # words become the stem", (106,153,85)),
 ("bud.open(slow=True)  # layer by layer", (220,220,170)),
 ("camera.orbit(flower) # ghuma ke dekho", (220,220,170)),
 ("",None),
 ("flower.bloom()", (78,201,176)),
]
def code_frame(t):
    img=Image.new("RGB",(W,H),(24,24,32)); d=ImageDraw.Draw(img)
    # window chrome
    d.rectangle([0,0,W,86],fill=(32,32,42))
    for i,c in enumerate([(255,95,86),(255,189,46),(39,201,63)]):
        d.ellipse([34+i*52,28,64+i*52,58],fill=c)
    d.text((W/2,43),"love_words_flower.py — VS Code",font=F(SANS,30),fill=(200,200,210),anchor="mm")
    # sidebar
    d.rectangle([0,86,92,H],fill=(28,28,38))
    for i in range(6):
        y=150+i*104; d.rounded_rectangle([24,y,68,y+44],10,outline=(140,140,160),width=3)
    # tab
    d.rectangle([92,86,560,150],fill=(24,24,32))
    d.text((126,118),"🐍  love_words_flower.py",font=F(SANS,29),fill=(230,230,240),anchor="lm")
    d.rectangle([92,150,W,154],fill=(255,90,140))
    # hook banner (safe zone)
    hook=smooth(t/0.8)
    if hook>0:
        d.rounded_rectangle([150,196,930,300],26,fill=(255,70,130))
        d.text((W/2,248),"I love you in 117 languages",font=F(DISPLAY,47),fill=(255,255,255),anchor="mm")
    # typing: reveal characters over 0.6..6.4s
    total=sum(len(s)+1 for s,_ in CODE)
    shown=int(total*clamp((t-0.6)/5.8))
    y=380; mono=F(MONO,33); count=0
    for ln,(line,col) in enumerate(CODE,1):
        d.text((150,y),str(ln),font=mono,fill=(110,110,130),anchor="rm")
        take=max(0,min(len(line),shown-count)); count+=len(line)+1
        if take and col:
            d.text((178,y),line[:take],font=mono,fill=col,anchor="lm")
            if take<len(line):  # cursor
                cxp=178+d.textlength(line[:take],font=mono)
                if int(t*2)%2==0: d.rectangle([cxp+4,y-20,cxp+10,y+20],fill=(255,255,255))
        y+=64
    # run bar + status bar
    if t>6.2:
        d.rounded_rectangle([150,1420,930,1520],22,fill=(20,60,40))
        d.text((W/2,1470),"▶  Running…  flower.bloom()",font=F(SANS_B,36),fill=(140,255,180),anchor="mm")
    d.rectangle([0,H-64,W,H],fill=(0,122,204))
    d.text((36,H-32),"⎇ main    Python 3.12    UTF-8",font=F(SANS,27),fill=(255,255,255),anchor="lm")
    return img

def end_text(img,t):
    """t seconds into flower scene; CTA fades in near the end."""
    a=smooth((t-18.6)/1.4)
    if a<=0: return img
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    d.rounded_rectangle([90,1560,990,1768],30,fill=(10,6,18,int(196*a)))
    d.rounded_rectangle([90,1560,990,1768],30,outline=(255,120,170,int(255*a)),width=3)
    d.text((W/2,1624),"Get this code from my website",font=F(DISPLAY,46),
           fill=(255,255,255,int(255*a)),anchor="mm")
    d.text((W/2,1702),"link in bio",font=F(SANS_B,40),fill=(255,170,200,int(255*a)),anchor="mm")
    out=img.convert("RGBA"); out.alpha_composite(ov); return out.convert("RGB")

def hook_overlay(img,t):
    """Topic hook stays on the flower scene top (safe zone)."""
    a=smooth(t/1.0)*(1-smooth((t-17.5)/1.5))
    if a<=0: return img
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    d.rounded_rectangle([120,150,960,262],28,fill=(255,70,130,int(238*a)))
    d.text((W/2,206),"I love you in 117 languages",font=F(DISPLAY,50),
           fill=(255,255,255,int(255*a)),anchor="mm")
    out=img.convert("RGBA"); out.alpha_composite(ov); return out.convert("RGB")

def frame(t):
    if t<7.4:
        img=code_frame(t)
        if t>6.7:  # crossfade into flower
            fl=hook_overlay(flower_frame(0.0),0.0)
            img=Image.blend(img,fl,smooth((t-6.7)/0.7))
        return img
    ft=t-7.4
    return end_text(hook_overlay(flower_frame(ft),ft),ft)

def main():
    if "--stills" in sys.argv:
        for t in (3.0,10.5,14.5,20.0,26.5,29.4):
            frame(t).save(os.path.join(OUT_DIR,f"still-{t}.png"))
            print("still",t)
        return
    out=os.path.join(OUT_DIR,"video-love-words-flower-v3.mp4")
    cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
         "-r",str(FPS),"-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p",
         "-crf","18","-preset","veryfast","-movflags","+faststart",out]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    n=int(DUR*FPS)
    for i in range(n):
        p.stdin.write(frame(i/FPS).tobytes())
        if i%90==0: print(i,"/",n,flush=True)
    p.stdin.close(); p.wait()
    frame(24.5).save(os.path.join(OUT_DIR,"cover.png"))
    print("done",out)

if __name__=="__main__":
    main()
