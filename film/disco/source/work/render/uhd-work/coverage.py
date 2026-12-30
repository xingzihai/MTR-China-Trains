"""Check 170 distinct models against the approved mix clock, UHD GOPs and PQ measurements."""
from pathlib import Path
from collections import Counter
import csv, json, os
from layout import base,work,model,recipe,gops,total,endof,starts,scene,checkpoint,rows,before
from retime import frame,bounds

def load_tsv(src):
 with open(src,encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter='\t'))

def check_timing():
 assert list(gops)+[total]==bounds and len(gops)==194 and total==7004
 assert len(starts)==23 and starts[0]==0 and starts[-1]==total and set(starts)<=set(bounds)
 cut=load_tsv(work/'逐拍剪辑表.tsv')
 assert len(cut)==len(gops)
 for n,r in zip(gops,cut):
  assert n==int(r['新首帧'])==frame(int(r['源首帧']))
  assert endof(n)==int(r['新结束帧（不含）'])==n+int(r['新帧数'])
  assert abs(float(r['音画误差 ms']))<=1000/120
 assert [r['代号'] for r in cut if r['代号']]==[r['key'] for r in rows]
 assert min(endof(n)-n for n in gops[4:174])>=32

def catalog():
 pack={}
 for src in sorted(base.glob('MTR-China-Trains/Fine/*/gallery/catalog.js')):
  raw=src.read_text()
  for vehicle in json.JSONDecoder().raw_decode(raw[raw.index('['):])[0]:
   key=vehicle['key'];assert key not in pack
   pack[key]=src.parts[-3]
 assert len(pack)==len(rows)==len(before)==170
 assert set(pack)=={s['key'] for s in rows}
 return pack

def audit():
 os.chdir(work)
 check_timing()
 pack=catalog()
 plan=load_tsv('shots.tsv')
 assert len(plan)==len(pack) and set(pack)=={s['key'] for s in plan}
 table=load_tsv('gops.tsv')
 assert [int(i['start_frame']) for i in table]==list(gops)
 for j,(a,b) in enumerate(zip(starts,starts[1:])):
  log=json.loads(Path('bands/%02d.json'%j).read_text())
  assert log.get('model')==model and log.get('recipe')==recipe
  assert (log['start'],log['end'])==(a,b)
  assert [r[0] for r in log['records']]==list(range(a,b))
  block=table[bounds.index(a):bounds.index(b)]
  assert all(int(g['chapter_index'])==j for g in block)
  assert [t[0] for t in log['gops']]==[int(g['start_frame']) for g in block]
  for g in block:
   n=int(g['start_frame']);m=checkpoint(n,verify=False)
   assert g['renderer']==scene(n) and int(g['qp'])==m['qp']
   assert m['records']==log['records'][n-a:endof(n)-a]
 motion=load_tsv('motion.tsv')
 expected=[r for r in rows if r['key'] in [r['plate'],'nx70','x70']]
 assert [m['key'] for m in motion]==[r['key'] for r in expected] and len(motion)==43
 for m,r in zip(motion,expected):
  n=frame(int(r['start_frame']))
  assert int(m['start_frame'])==n and int(m['frame_count'])==endof(n)-n
  assert 0<int(m['pairs'])<=endof(n)-n-1 and float(m['median_px_640'])>0
 with open('coverage.tsv','w',encoding='utf-8-sig') as f:
  print('拍号','车型编号','名称','系列','速度 km/h','排名','首帧（从 0 起）','开始时间（秒）','模型版本','画幅','场景','来源','出场段帧数','出场段时长（秒）',sep='\t',file=f)
  for i,(s,r,o) in enumerate(zip(plan,rows,before)):
   n=gops[i+4];duration=endof(n)-n
   assert int(s['start_frame'])==n==frame(int(r['start_frame'])) and int(s['beat'])==i+1 and s['key']==r['key']==o['key']
   assert (s['width'],s['height'],s['model'])==('3840','2160',model)
   assert s['rank']==r['rank'] and s['speed']==r['speed_kmh']
   assert s['action']=='new render' and s['renderer']==scene(n)
   print(i+1,s['key'],s['label'],{'Metro':'地铁','Rail':'铁路','Urban':'城市轨道'}[pack[s['key']]],s['speed'],s['rank'],n,'%.6f'%(n/60),s['model'],'3840×2160',s['renderer'],'本次原生渲染',duration,'%.6f'%(duration/60),sep='\t',file=f)
 print('Unique models',len(pack),dict(Counter(pack.values())))
 print('Reviewed',len(plan),'beats',len(gops),'GOPs',len(starts)-1,'chapters',total,'PQ measurements',len(motion),'tracking shots')
 print(dict(Counter(s['action'] for s in plan)))

if __name__=='__main__':audit()
