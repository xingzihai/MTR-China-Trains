from pathlib import Path
import json,sys,zipfile,csv,io,shutil
from hashlib import file_digest
src=Path(sys.argv[1]);root=Path(sys.argv[2])
with src.open('rb') as f:assert file_digest(f,'sha256').hexdigest()=='757b063d1262ba1bfc443c132234754474183d50395d1ca1a3aa172aec082fe5'
with zipfile.ZipFile(src) as z:
 data=json.loads(z.read('assets/mtr/mtr_custom_resources.json'))
 vs={v['id']:v for v in data['vehicles']}
 order={r[0]:r[-1].split(',') for r in list(csv.reader(io.StringIO(z.read('FORMATIONS.tsv').decode('utf-8-sig')),delimiter='\t'))[1:]}
 for sub,folder,prefix in [('Rail','cnrail','cn_'),('Metro','cnmetro','cmetro_'),('Urban','cnurban','curban_')]:
  base=root/'Fine'/sub
  pack=base/'pack'
  catalog=base/'gallery/catalog.js'
  decl,raw=catalog.read_text().split('=',1)
  cards=json.loads(raw.strip().rstrip(';'))
  for c in cards:
   ids=order[c['key']]
   info={a['id']:a for a in c['cars']+c['formation']}
   def entry(cid):
    v=vs[cid]
    return dict(info.get(cid,{}),id=cid,name=v['name'],length=v['length'],description=v['description'].splitlines()[0])
   c['formation']=[entry(cid) for cid in ids]
   c['cars']=[entry(cid) for cid in dict.fromkeys([v['id'] for v in c['cars']]+ids)]
   for key in ('totalLength','length','total_length'):
    if key in c:c[key]=round(sum(vs[i]['length'] for i in ids),4)
  catalog.write_text(decl+'= '+json.dumps(cards,ensure_ascii=False,indent=2)+';\n')
  sel=[v for k,v in vs.items() if k.startswith(prefix)]
  for k in z.namelist():
   if k.startswith('assets/mtr/'+folder+'/'):z.extract(k,pack)
  (pack/'assets/mtr/mtr_custom_resources.json').write_text(json.dumps({'vehicles':sel,'rails':data['rails'] if sub=='Urban' else []},ensure_ascii=False))
  print(sub,len(sel),len(cards),flush=True)
 assert len(vs)==634 and len(order)==170
