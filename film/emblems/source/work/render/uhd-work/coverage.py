"""Audit the 170 shots against the vehicle catalogs, prior cut, GOPs and PQ measurements."""
from layout import *
from collections import Counter
def load_tsv(src):
 with open(src) as f:return list(csv.DictReader(f,delimiter='\t'))
if __name__=='__main__':
 os.chdir(work)
 pack={}
 for src in sorted(base.glob('MTR-China-Trains/Fine/*/gallery/catalog.js')):
  raw=src.read_text()
  for vehicle in json.JSONDecoder().raw_decode(raw[raw.index('['):])[0]:
   key=vehicle['key']; assert key not in pack
   pack[key]=src.parts[-3]
 plan=load_tsv('shots.tsv')
 assert len(plan)==len(pack)==len(rows)==len(before)==170
 assert set(pack)=={s['key'] for s in plan}
 gops=load_tsv('gops.tsv')
 assert [int(i['start_frame']) for i in gops]==list(range(0,4656,24))
 assert len(starts)==23 and starts[0]==0 and starts[-1]==4656
 for j,(a,b) in enumerate(zip(starts,starts[1:])):
  log=json.loads(Path('bands/%02d.json'%j).read_text())
  assert log.get('model')==model and log.get('recipe')==recipe
  assert [r[0] for r in log['records']]==list(range(a,b))
  assert all(int(g['chapter_index'])==j for g in gops[a//24:b//24])
 for g in gops:
  n=int(g['start_frame']); m=checkpoint(n,verify=False)
  assert g['renderer']==scene(n) and int(g['qp'])==m['qp']
 with open('coverage.tsv','w',encoding='utf-8-sig') as f:
  print('拍号','车型编号','名称','系列','速度 km/h','排名','首帧（从 0 起）','开始时间（秒）','模型版本','画幅','场景','来源',sep='\t',file=f)
  for i,(s,r,o) in enumerate(zip(plan,rows,before)):
   n=96+i*24
   assert int(s['start_frame'])==n and int(s['beat'])==i+1 and s['key']==r['key']==o['key']
   assert (s['width'],s['height'],s['model'])==('3840','2160',model)
   assert s['rank']==r['rank'] and s['speed']==r['speed_kmh']
   assert s['action']=='new render' and s['renderer']==scene(n)
   print(i+1,s['key'],s['label'],{'Metro':'地铁','Rail':'铁路','Urban':'城市轨道'}[pack[s['key']]],s['speed'],s['rank'],n,'%.3f'%(n/60),s['model'],'3840×2160',s['renderer'],'本次原生渲染',sep='\t',file=f)
 motion=load_tsv('motion.tsv')
 expected=[r['key'] for r in rows if r['key'] in [r['plate'],'nx70','x70']]
 assert [m['key'] for m in motion]==expected and len(motion)==43
 assert all(float(r['median_px_640'])>0 for r in motion)
 print('Unique models',len(pack),dict(Counter(pack.values())))
 print('Reviewed',len(plan),'beats',len(gops),'GOPs',starts[-1],'PQ measurements',len(motion),'tracking shots')
 print(dict(Counter(s['action'] for s in plan)))
