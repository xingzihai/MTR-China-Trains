from pathlib import Path
import csv,sys,os
here=Path(__file__).resolve().parent
root=here.parent
prev=root.parent/'Velocity'
D=Path(os.getenv('SHIFT_TMP','/tmp/shift'))
D.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(prev/'source'))
from cut import *
root=here.parent
import av
full=full.copy()
assert full[41]=='nn1' and full[75]=='red'
full[41],full[75]=full[75],full[41]
sheets={'all':script(full),'short':script(short)}
edits={
 'short':[(0,'river'),(8,'gravity'),(12,'tunnel'),(16,'trace'),(20,'window'),(24,'alps'),(30,'span'),(35,'race'),(47,'atlas')],
 'all':[(0,'river'),(9,'street'),(25,'window'),(29,'alps'),(37,'gravity'),(43,'tunnel'),(45,'depot'),(61,'tunnel'),(69,'cabsee'),(77,'storm'),(85,'night'),(93,'trace'),(101,'freight'),(118,'window'),(122,'alps'),(129,'span'),(133,'race'),(153,'atlas')]}
external={'gravity','depot','race','atlas','street','freight','cabsee'}
def shots(ver):
 return [(-1,'launch',0,96)]+[(b,name,96+24*b,96+24*edits[ver][i+1][0] if i+1<len(edits[ver]) else length(ver)) for i,(b,name) in enumerate(edits[ver])]
def shot(ver,n):
 return next(s for s in shots(ver) if s[2]<=n<s[3])
def detail(ver,i):
 p=min((i-96)//24,len(sheets[ver])-1)
 k,d,v=sheets[ver][p]
 return k,d+v*(i-96-24*p)/60,p,(i-96-p*24)/24
def csvs():
 head,*data=list(csv.reader((prev/'车型与速度来源.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
 with (root/'逐拍表.tsv').open('w',encoding='utf-8-sig') as f:
  w=csv.writer(f,delimiter='\t',lineterminator='\n')
  w.writerow(head)
  for i,k in enumerate(full):
   row=next(r for r in data if r[-1]==k)
   assert int(row[5])==catalog[k]['speed']
   w.writerow([i+1,'%.1f'%(1.6+i*.4)]+row[2:])
 if __name__=='__main__':
  for ver in edits:
   for b,name,n,last in shots(ver):
    print(ver,'%.1f–%.1f'%(n/60,last/60),name,last-n,' '.join(e[0] for e in sheets[ver][b:max(0,last//24-4)]))
if __name__=='__main__':csvs()
