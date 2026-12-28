from playwright.sync_api import sync_playwright
from pathlib import Path
import time, sys, os, subprocess,json
ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parent
def setup(b,scene,scale=1):
 key,series=('cr400af','Rail') if scene=='cruise' else ('bj1','Metro') if scene=='brake' else ('sh14','Metro')
 p=b.new_page(offline=True,viewport={'width':1280,'height':720},device_scale_factor=scale)
 p.on('pageerror',lambda e:print('error',e))
 p.on('requestfailed',lambda r:print('failed',r.url[:55]))
 p.goto((ROOT/'Fine'/series/'三维看车.html').as_uri()+'?cab=1#'+key)
 p.wait_for_function('()=>ready&&driving&&frameID===0',timeout=110000)
 p.evaluate("""(kind)=>{
    frameID=1;dirty=()=>{};window.kind=kind;
    if(kind!=='brake'){
      document.querySelector('header').style.display='none';
      document.querySelector('footer').style.display='none';
    }
    const style=document.createElement('style');
    style.textContent='.cab .pad button{transition:none}.cab #panel button.flash{background:#f7bc6c!important;box-shadow:0 0 0 3px #fcd6a490!important;color:#1a2a47!important}';document.head.appendChild(style);
    window.first=tick=performance.now();
    if(kind==='brake'){
      notch=0;speed=3.24;effort=-.08;meters=420-stoppingDistance()+.116;
    }else{
      speed=kind==='cruise'?15.2:17.4;meters=kind==='cruise'?65:213;notch=kind==='cruise'?4:0;effort=kind==='cruise'?.26:0;
    }
    window.step=(i)=>{
      const t=i/24;
      const s=t=>{let v=Math.max(0,Math.min(1,t));return v*v*(3-2*v)};
      if(kind==='cruise'){
        let v=s((t-.14)/3.96);
        if([6,12,18].includes(i))handleCommand('up');
        pitch=.705-.549*v;fov=.72+.235*v;yaw=Math.PI-.185+.213*v;
      }else if(kind==='brake'){
        pitch=.295+.134*s((t-.2)/3.8);
        yaw=Math.PI+.05-.08*s(t/5.3);fov=.937+.067*s(t/3.6);
        if(i===0)handleCommand('service');
        if(i===104)handleCommand('door');
        document.querySelector('#b5').classList.toggle('flash',i<9);
        document.querySelector('#operate').classList.toggle('flash',i>=104&&i<113)
      }else{
        if(i===57)handleCommand('service');pitch=.099+.301*s((t-.55)/3.38);
        yaw=Math.PI-.155+.066*s(t/4);fov=.432+.518*s((t-.13)/3.7);
      }
      stepRun(1/24);if(progress!==dest)progress+=Math.sign(dest-progress)*Math.min(Math.abs(dest-progress),1000/24/1290);showSpeed();
      return [meters,speed,notch,progress,pitch,yaw,fov,cx,cy,cz,canvas.clientWidth,canvas.clientHeight]
    }
 }""",scene)
 return p
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,args=['--enable-unsafe-swiftshader','--disable-dev-shm-usage','--no-sandbox'])
 for scene in sys.argv[2:]:
  scale=float(os.environ.get('SIZE','1.25'))
  p=setup(b,scene,scale)
  kind=sys.argv[1]
  n=144 if scene=='brake' else 96
  out=OUT/scene;out.mkdir(exist_ok=True)
  import base64
  route=p.evaluate('''()=>{let d=new Uint8Array(window.cityRoute(active).buffer);let s="";for(let i=0;i<d.length;i+=16384)s+=String.fromCharCode(...d.subarray(i,i+16384));return btoa(s)}''')
  (out/'route.bin').write_bytes(base64.b64decode(route))
  active=p.evaluate('()=>active')
  (out/'active.json').write_text(json.dumps(active))
  states=[]
  print(scene,active['key'],len(route))
  if scene=='brake':
   p.evaluate('()=>canvas.style.visibility="hidden"')
   head,foot=[p.locator(x).bounding_box() for x in ['header','footer']]
   print(head,foot)
   p.screenshot(path=str(out/'head.png'),clip=head)
  for i in range(n):
   state=p.evaluate('i=>step(i)',i)
   states.append(state)
   if i%24==0 or i==n-1:print(i,state)
   if scene=='brake':
    p.screenshot(path=str(out/f'foot{i:03}.png'),clip=foot)
  (out/'states.json').write_text(json.dumps(states))
  p.close()
 b.close()
