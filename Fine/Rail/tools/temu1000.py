"""Taiwan Taroko Express, streamlined first generation tilt car."""
from twexpress import build
NOSE=5.35
BANDS=[(1.54,'f5f4ed'),(1.73,'f49523'),(2.89,'202933'),(3.09,'f5f4ed')]
def desk(key):return 2.86,0.
def front(m,root,end,serial=''):
    build(m,root,end,0,BANDS,desk('')[0])
