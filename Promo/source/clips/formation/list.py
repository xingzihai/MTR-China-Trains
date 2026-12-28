"""Capture the local MTR catalog in isolated Chromium at 24 fps, adding a visible pointer.
Run inside the MTR project. Requires Playwright + Chromium, Pillow, ffmpeg.
"""
from playwright.sync_api import sync_playwright
from pathlib import Path
import os,io,subprocess,math,sys
from PIL import Image,ImageFilter,ImageDraw
folder=Path(__file__).resolve().parent
source=(Path('Fine')/'列车总览.html').resolve()
w,h=1024,496
W,H=1920,1080
scale=W/w
gap=H-round(h*scale)
fps=24
def ease(z):
    z=min(1,max(0,z))
    return z*z*(3-2*z)
def bez(u,a,b,c,d):
    return (1-u)**3*a+3*u*(1-u)**2*b+3*u*u*(1-u)*c+u**3*d
def route(t,k):
    for i,(ta,x,y) in enumerate(k[:-1]):
        tb,tx,ty=k[i+1]
        if t<=tb:
            u=ease((t-ta)/(tb-ta))
            return (bez(u,x,x+.12*(tx-x),x+.86*(tx-x),tx),
                    bez(u,y,y+.45*(ty-y),y+.65*(ty-y),ty))
    return k[-1][1:]
def pointer(frame,x,y,clicks):
    r=135; ss=4; cx=cy=r*ss
    img=Image.new("RGBA",(r*ss*2,r*ss*2))
    canvas=ImageDraw.Draw(img)
    v=min([3]+[abs(dt) for dt,xx,yy in clicks])
    for dt,xx,yy in clicks:
        if 0<=dt<12 and abs(xx-x)<r and abs(yy-y)<r:
            xx=(xx-x+r)*ss
            yy=(yy-y+r)*ss
            k=1-(1-dt/12)**2
            d=ss*(14+47*k)
            pts=(xx-d,yy-d,xx+d,yy+d)
            canvas.ellipse(pts,fill=(247,155,43,int(78*(1-k))),outline=(255,187,59,int(255*(1-dt/12))),width=ss*4)
    pts=[(0,0),(3,40),(12.2,31.5),(20.3,48),(28.3,43.8),(20,28),(32,26.5),(0,0)]
    path=[(round(cx+dx*ss*(1-.16*(1-ease(v/3)))),round(cy+dy*ss*(1-.16*(1-ease(v/3))))) for dx,dy in pts]
    shadow=Image.new('RGBA',img.size)
    d=ImageDraw.Draw(shadow)
    d.polygon([(x+ss,y+ss*2) for x,y in path],fill=(4,18,38,174),outline=(4,18,38,185),width=ss*2)
    img=Image.alpha_composite(img,shadow.filter(ImageFilter.GaussianBlur(ss*2.5)))
    canvas=ImageDraw.Draw(img)
    canvas.line(path,fill='white',width=ss*5,joint='curve')
    canvas.polygon(path,fill='#102538')
    s=img.resize((r*2,r*2),Image.Resampling.LANCZOS)
    frame.paste(s,(round(x)-r,round(y)-r),s)
def center(b):
    return b['x']+b['width']*.59,b['y']+b['height']*.61
def encode():
    return subprocess.Popen(['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1920x1080','-framerate','24','-i','pipe:0','-vf','scale=out_color_matrix=bt709,format=yuv420p','-an','-c:v','libx264','-threads','3','-preset','fast','-crf','12','-g','48','-movflags','+faststart','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',str(folder/'list.mp4')],stdin=subprocess.PIPE)
def main():
    quick='--check' in sys.argv
    with sync_playwright() as p:
        # Headless Chromium uses its own in-memory clipboard. Never connect X11 or Wayland.
        env={k:v for k,v in os.environ.items() if k not in ['DISPLAY','WAYLAND_DISPLAY','XDG_RUNTIME_DIR','DBUS_SESSION_BUS_ADDRESS']}
        b=p.chromium.launch(headless=True,env=env,args=['--ozone-platform=headless'])
        ctx=b.new_context(viewport={'width':w,'height':h},locale='zh-CN',device_scale_factor=scale,permissions=['clipboard-write','clipboard-read'])
        page=ctx.new_page()
        page.goto(source.as_uri())
        page.evaluate("() => Promise.all([document.fonts.ready,document.querySelector('#hero').decode()]).then(()=>true)")
        button=page.locator('.actions .consist-open')
        btn=center(button.bounding_box())
        marker=page.locator('#formation-copy')
        cars=page.locator('#formation-cars')
        print('Click',btn,flush=True)
        matte=Image.new('RGB',(W,H),'#0d2135')
        gate=Image.new('L',(1,210))
        for i in range(210):
            gate.putpixel((0,i),round(255*ease((i-24)/36)))
        gate=gate.resize((W,210))
        v=None if quick else encode()
        k=[(0,472,329),(14,*btn),(21,*btn)]
        clicks=[]
        for t in range(96):
            if t==19:
                assert 'CR400AF' in page.locator('#formation-title').inner_text()
                assert page.locator('#formation-cars li').count()==8
                dist=cars.evaluate('l=>l.scrollHeight-l.clientHeight')
                copy=center(marker.bounding_box())
                print('Copy',copy,dist,flush=True)
                k.extend([(33,624,267),(48,647,303),(65,*copy),(78,*copy),(95,834,393)])
            if (43<t<=60):
                cars.evaluate('(l,x)=>l.scrollTop=x',round(dist*ease((t-43)/17)))
            x,y=route(t,k)
            page.mouse.move(x,y)
            if t in (17,67):page.mouse.down()
            if t in (18,68):
                page.mouse.up()
                clicks.append((t,x*scale,y*scale))
                if t==68:
                    page.wait_for_function("() => document.querySelector('#formation-status').textContent==='已复制整列清单'",timeout=2200)
                    verify=page.evaluate('async()=> (await navigator.clipboard.readText()).split("\\n")')
                    assert len(verify)==11 and 'CR400AF' in verify[0] and '尾车' in verify[-1],verify
                    print('Verified all 8 cars',flush=True)
            if quick and t not in (15,22,36,49,72,92):continue
            pic=Image.open(io.BytesIO(page.screenshot())).convert('RGB')
            assert pic.size==(W,H-gap),pic.size
            frame=matte.copy()
            frame.paste(pic,(0,0))
            frame.paste(matte.crop((0,H-210,W,H)),(0,H-210),gate)
            pointer(frame,x*scale,y*scale,[(t-start,xx,yy) for start,xx,yy in clicks])
            if t in (15,22,36,49,72,92):
                frame.save(folder/f'list-{t:02}.jpg',quality=96,subsampling=0)
                frame.resize((720,405),Image.Resampling.LANCZOS).save(folder/f'list-small-{t:02}.jpg',quality=92)
            if v:v.stdin.write(frame.tobytes())
        if v:
            v.stdin.close()
            assert v.wait()==0
        b.close()
if __name__=='__main__':main()
