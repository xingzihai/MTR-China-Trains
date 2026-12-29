"""Import the historical 154-shot camera database independently of later packs."""
import sys, types
from pathlib import Path
root=Path.cwd()
velocity=root/'Promo/Velocity/source'
for path in ['Promo/Prism/Focus/source','Promo/Prism/source','Promo/Velocity/source','Promo/Shift/source','Promo/Prism/Review/source','Promo/Prism/Atlas/source']:
 sys.path.append(str((root/path).resolve()))
src=velocity/'cut.py'
mod=types.ModuleType('cut')
mod.__file__=str(src)
sys.modules['cut']=mod
s=src.read_text().replace('assert len(catalog)==154', "catalog={k:v for k,v in catalog.items() if 'speed' in v and 'note2' in v}\nassert len(catalog)==154,len(catalog)")
exec(compile(s,str(src),'exec'),mod.__dict__)
