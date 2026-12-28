"""EMU900 with a green smile rail and wide polished black cowl."""
from twcommuter import shell
NOSE=4.08
SIL='cbd1d4'
BANDS=[(1.495,SIL),(1.734,'79bc42'),(1.78,'3f6343'),(1.857,SIL),(2.82,'202832'),(3.09,SIL)]
def desk(key):return 2.62,0.
def front(m,root,end,serial=''):
    shell(m,root,end,True,serial)
