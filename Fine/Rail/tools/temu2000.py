"""Taiwan Puyuma Express, white shoulders flanking the scarlet fairing."""
from twexpress import build
NOSE=4.95
BANDS=[(1.18,'f6f7f3'),(1.26,'da1d39'),(1.31,'f6f7f3'),(1.54,'da1d39'),(3.09,'f6f7f3')]
def desk(key):return 2.41,0.
def front(m,root,end,serial=''):
    build(m,root,end,1,BANDS,desk('')[0])
def decorate(m,left,right,cab,role):
    if not cab or right-left<3.4 or right<3:return
    for s in (-1,1):
        # Thin diagonal pinstripes sweep towards the nose, below the side glazing.
        for k in (-.14,0):
            a=right-1.92+k
            m.face([(s*1.425,1.071,a),(s*1.425,1.071,a+.09),(s*1.425,1.858,a+.95),(s*1.425,1.811,a+.798)],'da1d39',normal=(s,0,0))
