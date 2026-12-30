"""Extract just the 131 already native UHD shots, without decoding or re-encoding."""
from layout import *
import av,struct,hashlib,subprocess as sp
os.chdir(work)
def units(data):
 i=0
 while i<len(data):
  length=struct.unpack_from('>I',data,i)[0];i+=4
  b=data[i:i+length];i+=length
  assert len(b)==length and length>1
  yield (b[0]>>1)&63,b
 assert i==len(data)
def check(f):
 seen=0
 data=b'';stored={}
 with av.open(str(f)) as mp4:
  for pkt in mp4.demux(video=0):
   if not pkt.size:continue
   n=seen;seen+=1
   assert pkt.is_keyframe==(n%24==0) and n==round(pkt.pts*pkt.time_base*60)
   if scene(n):continue
   if n%24==0:out=Path(f'base/{n:04}.hevc').open('wb')
   vcl=[]
   for typ,b in units(bytes(pkt)):
    if typ in [32,33,34] or typ<=31:
     out.write(b'\0\0\0\1'+b)
     if typ<=31:vcl.append(b)
   assert len(vcl)==1
   stored[n]=hashlib.sha256(vcl[0]).hexdigest()
   if n%24==23:out.close()
 assert len(stored)==3144 and seen==4656
 for f in Path('base').glob('????.hevc'):
  assert f.open('rb').read(5)==bytes([0,0,0,1,64]),f
 expected=json.loads(Path('base/hashes.json').read_text())
 if {str(i):v for i,v in stored.items()}!=expected:
  raise ValueError('Native picture payloads differ from the reference')
 print('verified',seen,'packets, preserved',len(stored),'native VCL units')
if __name__=="__main__":
 with prev.open('rb') as f:
  if hashlib.file_digest(f,'sha256').hexdigest() not in {
    'fbf0eae3d959930615e2d10b5095e066a47e0aa982d18f85e150079ddafdd3fa',
    '8cf4f1657accd1ee8024aaa84a8ff17a71c2a57e58a9df8c26feaf8cbc8923c4'}:
   raise ValueError('Expected the unmodified v1.2.1 MP4 or original intermediate master')
 for d in ('audio','base','bands','work'):Path(d).mkdir(exist_ok=True)
 sp.run(['ffmpeg','-y','-v','error','-i',prev,'-map','0:a:0','-c:a','copy','audio/170.m4a'],check=True)
 check(prev)
