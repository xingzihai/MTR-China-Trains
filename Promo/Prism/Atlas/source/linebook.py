"""Bind the film cut list to the researched line and station ledger."""
from pathlib import Path
import csv
src=Path(__file__).resolve().parent
home=src.parent
prior=home.parent/'Review'
cache=Path('/tmp/patlas')
old=Path('/tmp/prism-firstwatch')
def read(path):
 with path.open(encoding='utf-8-sig') as f:return list(csv.reader(f,delimiter='\t'))
rows=read(home.parent/'逐拍表.tsv')[1:]
cars={row[-1]:row for row in rows}
keys={'all':list(cars),'short':[r[-1] for r in sorted((r for r in rows if r[2]),key=lambda r:float(r[2]))]}
routes={}
for name in ('tram','rapid','rail','yard/routes','platform/routes','monsoon/routes'):
 for k,site,address,copy in read(src/(name+'.tsv')):
  assert k not in routes and address.startswith(('http://','https://')) and site
  routes[k]=(site,address,copy)
assert len(routes)==154 and set(routes)==set(keys['all']),(set(keys['all'])-set(routes),len(routes))
assert len(keys['short'])==len(set(keys['short']))==48
for ver in keys:
 for i,k in enumerate(keys[ver]):
  assert abs(float(cars[k][2 if ver=='short' else 1]) - (1.6+i*.4))<.001
routes['gz18']=('冼村','https://www.gz.gov.cn/zwfw/zxfw/content/post_7795841.html','冼村站服务珠江新城东侧，画面将地下快线与珠江两岸合入同一幅画。')
bonus={k:(site,url,note) for k,site,url,note in read(src/'rapid_short.tsv')}
def node(ver,k):return (bonus.get(k) if ver=='short' else None) or routes[k]
def export():
 with (home/'沿线图录.tsv').open('w',encoding='utf-8-sig') as f:
  out=csv.writer(f,delimiter='\t',lineterminator='\n')
  out.writerow('拍号 全版秒 精剪秒 车型 线路节点或题材 取景参考 线路资料 精剪特殊节点 精剪特殊说明 精剪资料 车型编号'.split())
  for k in keys['all']:
   a,b,c,name,*_=cars[k]
   p,u,m=routes[k]; s,v,o=bonus.get(k,('','',''))
   out.writerow([a,b,c,name,p,m,u,s,o,v,k])
if __name__=='__main__':export()
