# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
import os,sys,hashlib,csv,zipfile,zlib,struct,json,subprocess
if not __debug__:raise SystemExit("Use Python without -O")
d=Path(__file__).resolve().parent
u=d/'work/render/uhd-work'
sys.path.insert(0,str(u))
from layout import base,rows,checkpoint,inputs,path
from package import filename
os.chdir(u)
def source():
 raw=Path(os.environ['MTR_EMBLEMS_PACK']).expanduser().resolve(strict=True)
 with raw.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 assert sha=='757b063d1262ba1bfc443c132234754474183d50395d1ca1a3aa172aec082fe5'
 with zipfile.ZipFile(raw) as z:
  parts={'Rail':'cnrail','Metro':'cnmetro','Urban':'cnurban'}
  counts={}
  vs={v['id']:v for v in json.loads(z.read('assets/mtr/mtr_custom_resources.json'))['vehicles']}
  order={r[0]:r[-1].split(',') for r in list(csv.reader(z.read('FORMATIONS.tsv').decode('utf-8-sig').splitlines(),delimiter='\t'))[1:]}
  trainids=set();cars={}
  for series,asset in parts.items():
   top=base/'MTR-China-Trains/Fine'/series
   pack=top/'pack'
   vehicle=json.loads((pack/'assets/mtr/mtr_custom_resources.json').read_bytes())['vehicles']
   for car in vehicle:assert car==vs[car['id']];cars[car['id']]=car
   manifest=json.loads((top/'gallery/catalog.js').read_text().split('=',1)[1].strip().rstrip(';'))
   for c in manifest:
    key=c['key']
    assert key not in trainids
    trainids.add(key)
    assert [q['id'] for q in c['formation']]==order[key]
   symbols=0;textures=0;obj=0
   for info in z.infolist():
    if not info.filename.startswith('assets/mtr/'+asset+'/') or info.is_dir():continue
    local=pack/info.filename
    assert local.stat().st_size==info.file_size and zlib.crc32(local.read_bytes())==info.CRC,info.filename
    symbols+=1
    textures+=int(local.suffix=='.png')
    obj+=int(local.suffix=='.obj')
   counts[series]=dict(staged_files=symbols,textures=textures,objects=obj,vehicles=len(vehicle),formations=len(manifest))
  assert len(cars)==len(vs)==634 and len(trainids)==170 and set(order)==trainids=={r['key'] for r in rows}
  info={'pack_sha256':sha,'staged_input_counts':counts}
  print(info)
  (d/'inputs.json').write_text(json.dumps(info,indent=2))
def pictures():
 progress=d/'native-verified.tsv'
 done={}
 if progress.exists():
  for row in progress.read_text().splitlines():
   k,size,time,fp=row.split('\t')
   done[int(k)]=(int(size),int(time),fp)
 with progress.open('a',buffering=1) as f:
  for i in range(4656):
   p=path(i)
   if not p.is_file():continue
   size,mtime=p.stat().st_size,p.stat().st_mtime_ns
   if i in done and done[i][:2]==(size,mtime):continue
   raw=p.read_bytes()
   if raw[-12:]!=bytes.fromhex('0000000049454e44ae426082'):continue
   assert raw[:8]==bytes.fromhex('89504e470d0a1a0a') and struct.unpack('>II',raw[16:24])==(3840,2160),p
   b=memoryview(raw);loc=8
   while loc<size:
    n=struct.unpack('>I',b[loc:loc+4])[0]
    assert zlib.crc32(b[loc+4:loc+8+n])==struct.unpack('>I',b[loc+8+n:loc+12+n])[0],p
    loc+=12+n
   assert loc==size
   fp=hashlib.sha256(raw).hexdigest()
   print(i,size,mtime,fp,sep='\t',file=f)
   done[i]=(size,mtime,fp)
 print('verified native PNGs',len(done),'unique',len({r[2] for r in done.values()}))
 return done
def av(name):
 data=subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_entries','packet=pts,duration,size,data_hash','-show_data_hash','sha256','-of','csv=p=0',name])
 return data
def movie():
 from fractions import Fraction
 img=pictures()
 assert len(img)==4656
 for n in range(0,4656,24):
  m=checkpoint(n,verify=True)
  for i in range(n,n+24):assert m['inputs'][str(path(i))]==list(img[i][:2])
 before=av(os.environ['MTR_MASTER']);after=av(filename)
 assert before==after and len(after.strip().splitlines())==910
 src,final=[json.loads(subprocess.check_output(['ffprobe','-v','error','-show_chapters','-of','json',p]))['chapters'] for p in (os.environ['MTR_MASTER'],filename)]
 def timeline(rows):
  return [(Fraction(r['time_base'])*r['start'],Fraction(r['time_base'])*r['end'],r['tags']['title']) for r in rows]
 assert timeline(src)==timeline(final) and len(final)==22
 summary=json.loads((d/'inputs.json').read_text())
 summary.update(native_uhd_pngs_crc_verified=len(img),unique_pngs=len({r[2] for r in img.values()}),hevc_gops_verified=194,original_alac_packets_verified=910,original_chapters_verified=22)
 print(json.dumps(summary,indent=2))
 (d/'verified.json').write_text(json.dumps(summary,indent=2))
if __name__=='__main__':
 for mode in sys.argv[1:]:{'source':source,'pictures':pictures,'movie':movie}[mode]()
