"""First-generation stainless-steel local EMU with a blue cab and yellow smile."""
from twcommuter import shell
NOSE=3.92
SIL='bec9d0'
BANDS=[(1.37,SIL),(1.65,'174e94'),(1.785,'ffcb31'),(1.83,'174e94'),(2.89,SIL),(3.045,'1b579f'),(3.09,SIL)]
def desk(key):return 2.66,0.
def front(m,root,end,serial=''):
    shell(m,root,end,False,serial)
