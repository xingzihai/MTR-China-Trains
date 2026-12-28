"""Key art from the alternate 4xMSAA take on the high speed bridge."""
from finish import *
def poster(which=1):
 im=sk.Image.MakeFromEncoded(sk.Data.MakeFromFileName(str(D/'race'/f'poster-{which}.jpg')))
 cv.drawImageRect(im,sk.Rect.MakeWH(W,H),sk.SamplingOptions(sk.CubicResampler.Mitchell()))
 cv.drawRect(sk.Rect.MakeWH(W,H),gradient(-30,80,766,638,[(SHADE,.75),(SHADE,.51),(SHADE,.10),(SHADE,0)],[0,.42,.79,1.]))
 shade(0,0,W,156,SHADE,.51,0)
 shade(0,773,W,307,SHADE,0,.7)
 # route mark
 logo(93,106,1.17);txt("追加包",455,105,36,PAPER,1,0,-.11)
 wordmark(89,381,241,1,1.5)
 txt('S H I F T',716,386,47,ICE,1,3)
 # lead and tail alignment
 txt('154 款编组',97,482,59,PAPER,1,0,-.116,0,0,True)
 quad(435,440,6,44,14,ICE)
 txt('一拍一车',480,482,59,PAPER,1,0,-.116,0,0,True)
 txt('powered by xingzihai',1824,1001,28,PAPER,.94,1,-.07,1,0,True)
 quad(90,998,68,4,1,ICE)
 txt('github.com/xingzihai/MTR-China-Trains',186,1005,31,PAPER,.95,2,0)
 save(root/'轨变-封面.jpg',1920)
if __name__=='__main__':poster()
