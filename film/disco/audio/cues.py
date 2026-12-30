#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Offline diegetic effects. 194 edit intervals, 60 fps, 48 kHz. No music."""
import argparse, csv, json, subprocess
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy import signal,ndimage
import field as x

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--timeline', type=Path, required=True)
parser.add_argument('--out',type=Path,required=True)
args=parser.parse_args()
fps,fs=60,x.fs
source=np.arange(195)*24
edges=json.loads((args.timeline/'节拍帧.json').read_text(encoding='utf-8-sig'))
if not (isinstance(edges,list) and len(edges)==195 and all(type(q)==int for q in edges)
        and edges[0]==0 and min(np.diff(edges))>=4 and edges[-1]<=21600):
    raise ValueError('需要 195 个整数帧号，首帧为 0，各间隔至少 4 帧，全长上限 6 分钟')
out=args.out.resolve()
out.mkdir(parents=True,exist_ok=True)
length=edges[-1]*800
knots=json.loads((args.timeline/'变速锚点.json').read_text())
source_pts,destination_pts=zip(*knots)
assert dict(knots).items()>=dict(zip(source,edges)).items()
def frame(f):
    if not 0<=f<=4656:raise ValueError(f)
    return int(round(float(np.interp(f,source_pts,destination_pts))))
def ts(f):
    return frame(f)/fps
def span(a,b):
    return ts(b)-ts(a)
events=[]
# Read the same 170 vehicles and 22 chapter groups directly from the P2 edit.
with (args.timeline/'逐拍剪辑表.tsv').open(encoding='utf-8-sig') as f:
    cuts=list(csv.DictReader(f,delimiter='\t'))
assert len(cuts)==len(edges)-1 and len(knots)==198 and edges[-1]==7004
chapters=[]
rows=[]
for j,cut in enumerate(cuts):
    start=int(cut['源首帧'])
    assert start==j*24 and int(cut['新首帧'])==edges[j] and int(cut['新结束帧（不含）'])==edges[j+1]
    if not chapters or chapters[-1]['title']!=cut['章节']:
        chapters.append(dict(title=cut['章节'],START=start))
    chapters[-1]['END']=start+24
    if cut['代号']:
        rows.append(dict(key=cut['代号'], label=cut['车型'], start_frame=start, speed_kmh=cut['速度 km/h']))
assert len(rows)==170 and all(int(row['start_frame'])==96+i*24 for i,row in enumerate(rows))
nonsteel=set('byd whsky cdsky teda cq3 cq2n cq2 red tpbr wu1 wu2 bs1 fhm csm smt'.split())
spans=[(0,120),(4176,4656)]
spans.extend((int(i['start_frame']),int(i['start_frame'])+24) for i in rows if i['key'] in nonsteel)
assert len(chapters)==22 and int(chapters[-1]['END'])==4656
def cue(f,label):
    events.append((frame(f),frame(f)*800,str(round(ts(f),6)),f,stem,label))
def layer(code):
    global stem
    stem=code
    x.mix=buses[code]=np.zeros((length,2),dtype='f')
def ambience(a,b,g,kind):
    d=span(a,b)
    if d<0.01:return
    cue(a,kind+' 环境底声')
    x.texture(ts(a),d,g,kind,min(.22,d*.2),min(.43,d*.26))
def passby(f,width,g,side,amount=1):
    d=np.clip(span(max(0,f-width//2),min(f+width//2,4656)),.22,2.3)
    cue(f,'风压中心 '+('左 → 右' if side>0 else '右 → 左'))
    x.sweep(ts(f)-d*.52,d,g,side,amount)
def rumble(f,g,pan=0):
    cue(f,'掠过低频与金属尾振')
    t=x.time(.59)
    sig=(x.osc(t,45+66*np.exp(-t*43))+.31*x.band(t,52,156))*np.exp(-8*t)
    sig+=.2*x.band(t,236,1270)*np.exp(-49*t)
    x.sound(ts(f),sig*x.env(t,.004,.09),g,pan,'field',-19)
def drive(a,b,g,lo,hi,pan=0):
    cue(a,'牵引电机')
    d=span(a,b)
    x.inverter(ts(a),d,g,lo,hi,pan,min(.15,d*.2),min(.36,d*.3))
def steel(a,b,speed,level,mode='field',inside=False,pan=0):
    cue(a,'轮轨接缝')
    x.bogies(ts(a),span(a,b),speed/3.6,level,mode,inside,pan)
def toggle(f,g,p,mode='cab'):
    cue(f,'接触器吸合')
    x.bump(ts(f),g,p,mode,.48)
    x.bump(ts(f)+.037,g-4,p*.8,mode,.25)
def air(f,d,g,p):
    cue(f,'气阀释放')
    x.hiss(ts(f),d,g,p)
def zipper(a,b,g,direction):
    cue(a,'切面扫描')
    d=span(a,b)
    t=x.time(d)
    sweep=t/d
    amp=x.env(t,max(.01,d*.27),max(.02,d*.31))
    sig=x.band(t,1450,3950)*.36+x.band(t,400,810)*.40
    sig+=.13*x.band(t,4900,11200)
    sig*=1+.24*x.drift(t,80)
    x.sound(ts(a),sig*amp,g,direction*(sweep-.5)*1.45,'city',-21)

buses={}
layer('01-wind')
# Blended sound beds bridge related cuts. Pressure accents follow only key passes.
for a,b,g,kind in [
    (0,100,-35,'cabin'),(8,100,-34,'wind'),(91,349,-35,'street'),
    (323,752,-34,'street'),(324,750,-39,'wind'),(742,853,-38,'cabin'),
    (835,1052,-33,'street'),(1010,1282,-32,'wind'),(1255,1464,-35,'cabin'),
    (1416,1674,-33,'wind'),(1644,1879,-38,'cabin'),(1863,2074,-31,'cabin'),
    (2040,2346,-36,'street'),(2304,2578,-33,'wind'),(2550,2769,-37,'cabin'),
    (2745,3094,-33,'street'),(2946,3299,-34,'wind'),(3264,3400,-33,'wind'),
    (3368,3565,-36,'wind'),(3532,3672,-33,'wind'),(3640,3853,-31,'wind'),
    (3828,3970,-30,'wind'),(3924,4155,-30,'wind'),(4144,4288,-27,'wind'),
    (4257,4656,-42,'cabin')]:
    ambience(a,b,g,kind)
for event in [
    (44,59,-24,1,.45),(95,79,-19,-1,.6),(237,39,-27,1),(331,59,-24,-1),
    (472,44,-26,-1),(622,56,-26,1),(743,46,-24,1),(837,61,-27,-1),
    (984,45,-27,1),(1033,72,-21,-1),(1132,57,-26,1),(1265,65,-24,-1),
    (1452,39,-25,1),(1535,54,-24,-1),(1644,46,-25,1),(1868,53,-24,-1),
    (1919,69,-20,1),(2016,52,-22,-1),(2070,52,-25,1),(2181,68,-26,-1),
    (2325,68,-22,1),(2421,45,-25,-1),(2544,55,-24,-1),(2758,60,-20,1),
    (2891,58,-25,-1),(3046,62,-23,1),(3164,55,-24,-1),(3289,68,-22,1),
    (3383,54,-22,-1),(3494,59,-24,1),(3550,78,-22,1),(3648,80,-19,-1),
    (3709,98,-20,1),(3743,72,-19,-1),(3817,61,-23,1),(3840,53,-23,-1),
    (3912,46,-25,-1),(3958,48,-20,1),(4032,68,-22,-1),(4104,59,-19,1),
    (4143,31,-18,-1),(4152,50,-16,1,.4),(4182,39,-23,-1,.3),
    (4224,91,-17,-1,.64),(4272,58,-23,1,.3)]:
    passby(*event)
# Fine mist with transient drops on the wet platform.
cue(2064,'站台雨幕')
d=span(2064,2328)
t=x.time(d)
for p in (-.78,.17,.74):
    x.sound(ts(2064),x.band(t,2600,10900,2)*x.env(t,.26,.3),-46,p)
for seconds in x.rng.uniform(0,d*.9,int(d*18)):
    t=x.time(.054)
    body=x.band(t,1950,4700)*np.exp(-145*t)+.18*x.osc(t,x.rng.uniform(770,1420)+4000*t)*np.exp(-91*t)
    x.sound(ts(2064)+seconds,body*x.env(t,.001,.007),x.rng.uniform(-49,-39),x.rng.uniform(-.87,.87))
layer('02-rail')
for a,b,speed,level in [(120,218,40,-30),(264,433,66,-33),(456,733,70,-32),
    (836,1030,70,-32),(1176,1245,80,-33),(1296,1630,80,-31),(1896,2060,80,-32),
    (2064,2290,80,-32),(2304,2376,90,-32),(2400,2565,100,-32),(2640,2708,100,-32),
    (2760,3072,120,-27),(3072,3288,128,-31),(3288,3384,150,-31),(3408,3552,160,-32),
    (3552,3648,185,-31),(3648,3840,255,-34),(3840,3960,310,-36),(3960,4152,350,-37)]:
    inside=1896<=a<2064
    steel(a,b,speed,level,'cab' if inside else 'city' if a<2708 else 'field',inside)
    ambience(a,b,level-4,'cabin' if inside else 'wheel' if a<2760 else 'train')
# Independently silence the entire rail bus for non-steel-wheel shots, including reflections.
for a,b in spans:
    lo,hi=frame(a)*800,frame(b)*800
    radius=1440
    ramp=np.sin(np.linspace(0,np.pi/2,radius))**2
    if lo>=radius:x.mix[lo-radius:lo]*=ramp[::-1,None]
    x.mix[lo:hi]=0
    if hi+radius<=len(x.mix):x.mix[hi:hi+radius]*=ramp[:,None]

layer('03-machines')
toggle(4,-24,-.09)
drive(10,92,-30,50,105,.12)
for f,g in [(120,-23),(142,-25)]:cue(f,'叮叮车铜铃');x.bell(ts(f),g)
drive(186,239,-33,82,130,-.32)
drive(364,483,-34,84,116,.18)
air(548,.58,-30,.36)
drive(1041,1152,-32,96,130,-.24)
toggle(1272,-25,.17)
air(1276,.78,-27,-.20)
drive(1295,1458,-32,49,140,.08)
drive(1500,1584,-34,139,123,-.14)
cue(1632,'制动')
x.brake(ts(1632),ts(1702),-30)
air(1674,.54,-28,.17)
cue(1734,'成都 3 号线双扇门解锁')
cue(1773,'双扇门到位')
x.doors(ts(1734),ts(1773),-22)
toggle(1859,-27,.4)
drive(1872,1952,-32,70,134,.14)
toggle(2038,-30,-.19)
drive(2326,2408,-33,88,133,-.27)
toggle(2568,-26,-.31)
cue(2640,'柴油机远鸣')
x.horn(ts(2640),.29,-31,-.29,True)
toggle(2760,-23,.21,'city')
air(2811,.60,-28,-.33)
toggle(2952,-24,-.25,'field')
air(2960,.48,-27,.2)
toggle(3048,-25,.18,'field')
drive(3081,3179,-32,91,143,.08)
cue(3432,'机车鸣笛与山谷早反射')
x.horn(ts(3432),min(.54,span(3432,3464)),-27,.28,True)
drive(3531,3649,-31,103,164,-.25)
drive(3648,3738,-30,118,144,-.4)
drive(3696,3781,-32,153,127,.37)
drive(3960,4104,-33,92,170,.14)
drive(4152,4252,-29,117,66,-.03)
for f in (4296,4368,4488,4560):toggle(f,-32 if f!=4488 else -29,.15 if f%48==0 else -.18)

layer('04-cuts')
for f,g in [(49,-23),(96,-19),(336,-24),(744,-22),(840,-24),(1032,-22),
            (1272,-21),(1488,-24),(1656,-25),(1872,-21),(2064,-26),(2328,-23),
            (2568,-23),(2760,-18),(2952,-23),(3072,-24),(3288,-24),(3384,-22),
            (3552,-24),(3648,-19),(3744,-23),(3840,-21),(3960,-21),
            (4104,-23),(4128,-23),(4152,-17),(4224,-19),(4272,-21),(4488,-24)]:
    rumble(f,g)
for e in [(77,96,-29,1),(729,744,-26,-1),(748,764,-32,1),(788,803,-32,-1),
          (818,840,-30,1),(1640,1656,-31,-1),(1716,1735,-29,-1),(1841,1860,-30,1),
          (2550,2568,-26,-1),(2580,2615,-32,1),(2654,2682,-32,-1),(2733,2760,-28,1),
          (3362,3384,-29,-1),(3532,3552,-29,1),(3827,3840,-26,-1),
          (3852,3863,-30,1),(3894,3912,-29,-1),(3934,3960,-27,1),
          (4138,4152,-28,-1),(4254,4272,-27,1),(4458,4488,-34,-1)]:zipper(*e)

# Filter and linked headroom for all stems. Their unity-gain sum is the reference mix.
for k,z in buses.items():
    hp=signal.butter(2,29,btype='highpass',fs=fs,output='sos')
    z[:]=signal.sosfilt(hp,z,axis=0)
    z[:640]*=np.linspace(0,1,640,dtype='f')[:,None]
    z[-9600:]*=np.linspace(1,0,9600,dtype='f')[:,None]
    if k=='02-rail':
        for a,b in spans:z[frame(a)*800:frame(b)*800]=0
mix=sum(buses.values())
peak=ndimage.maximum_filter1d(np.max(np.abs(mix),axis=1),size=2401)
coef=ndimage.uniform_filter1d(np.minimum(1,x.db(-5.5)/np.maximum(1e-8,peak)),size=1601)
for k,z in buses.items():
    z*=coef[:,None]
    sf.write(out/(k+'.wav'),z,fs,subtype='FLOAT')
mix=sum(buses.values())
assert np.isfinite(mix).all() and np.max(abs(mix))<.6
sf.write(out/'sfx.wav',mix,fs,subtype='PCM_24')
def save(name,header,data):
    with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(header);w.writerows(data)
save('拟音落点.tsv',['目标帧','采样点','秒','源帧','分轨','事件'],sorted(events))
save('车辆时间码.tsv',['代号','车型','开始帧','下一拍','采样点','速度 km/h','轮轨通道'],
     [[r['key'],r['label'],frame(i),frame(i+24),frame(i)*800,r['speed_kmh'],'禁用' if r['key'] in nonsteel else '常规']
      for r in rows for i in [int(r['start_frame'])]])
save('章节时间码.tsv',['章节','开始帧','结束帧'],[[c['title'],frame(int(c['START'])),frame(int(c['END']))] for c in chapters])
(out/'edges.json').write_text(json.dumps(edges)+'\n')
sumdisk=sum(sf.read(out/(k+'.wav'),dtype='float32')[0] for k in buses)
error=np.max(np.abs(sumdisk-sf.read(out/'sfx.wav',dtype='float32')[0]))
assert error<2e-7
assert all(np.count_nonzero(buses['02-rail'][frame(a)*800:frame(b)*800])==0 for a,b in spans)
assert all(e[0]*800==e[1] for e in events)
stats={'frames':edges[-1],'samples':length,'seconds':length/fs,'events':len(events),'mix_peak_dBFS':20*np.log10(float(np.max(np.abs(mix)))),'unity_gain_sum_error':float(error),'rail_silent_checks':len(spans)}
print(stats)
try:
    ff=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-threads','1','-i',str(out/'sfx.wav'),'-filter_threads','1','-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True,check=True)
    result=json.loads(ff.stderr[ff.stderr.rfind('{'):])
    stats.update(LUFS=float(result['input_i']),true_peak_dBTP=float(result['input_tp']),LRA_LU=float(result['input_lra']))
except FileNotFoundError:pass
(out/'校验.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n')
print(stats)
