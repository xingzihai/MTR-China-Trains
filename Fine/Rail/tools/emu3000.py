"""Intercity EMU3000 in its original dark glass and porcelain white finish."""
from twexpress import build
NOSE=4.65
BANDS=[(3.09,'f2f5f5')]
def desk(key):return 1.46,0.
def front(m,root,end,serial=''):
    build(m,root,end,2,BANDS,desk('')[0])
