"""Small single-ink emblems. References and placement limits in docs/urban-marks.md."""
# SPDX-License-Identifier: AGPL-3.0-only
from math import cos, sin, tau
from PIL import Image, ImageDraw

# Keyed to specific liveries rather than a city-wide assumption.
SUPPORTED = frozenset(('smt','whsky','wht','cq2','cq2n','cq3','hkt','hkt2','lr1','lr5',
                       'byd','csm','khlrt','bs1','tpbr','wu1','wu2','dhlrt','tpyel','gzh','ha','szlh','szu1','szu2'))

def _path(start,*parts):
    """Sample cubic curves in a 1000-unit square."""
    points=[start]
    for seg in parts:
        if len(seg)==2:
            points.append(seg)
        else:
            x,y=points[-1]
            a,b,c,d,e,f=seg
            for j in range(1,65):
                t=j/64
                u=1-t
                points.append((x*u**3+3*a*t*u*u+3*c*t*t*u+e*t**3,
                               y*u**3+3*b*t*u*u+3*d*t*t*u+f*t**3))
    return points

def mark(key,color,size,*,_green=False):
    """Return an anti-aliased RGBA study or None when no mark is substantiated."""
    if key not in SUPPORTED:
        return None
    if key in ('lr1','lr5','tpbr','gzh'):
        from . import metro_marks
        return metro_marks.mark({'tpbr':'tp301','gzh':'gz1'}.get(key,'hkm'),color,size)
    n=max(640,4*size)
    mask=Image.new('L',(n,n))
    draw=ImageDraw.Draw(mask)
    def shape(points,value=255):
        draw.polygon([(round(x*(n-1)/1000),round(y*(n-1)/1000)) for x,y in points],fill=value)
    def path(*segments,value=255):
        shape(_path(*segments),value)
    def oval(x,y,rx,ry,value=255):
        shape([(x+rx*cos(tau*i/180),y+ry*sin(tau*i/180)) for i in range(180)],value)
    if key=='smt':
        # The stem of the upper ribbon terminates in line with the right edge of T.
        path((224,368),(412,254,712,206,952,217),(952,310),(642,285,411,309,224,368))
        path((952,355),(952,526),(615,435,-315,541,366,696),
             (-422,608,356,322,952,355))
        path((642,615),(572,577,494,607,498,657),(500,706,603,704,592,734),
             (586,754,526,740,501,723),(493,761),(552,799,648,787,644,729),
             (643,677,540,676,550,650),(559,633,611,645,631,654))
        path((665,776),(665,607),(712,607),(755,672),(797,607),(840,607),
             (840,776),(797,776),(797,669),(755,738),(709,669),(709,776))
        path((851,607),(988,607),(988,644),(941,644),(941,776),(897,776),(897,644),(851,644))
    elif key in ('cq2','cq2n','cq3'):
        # The vertical feet of C and R align. Preserve both slots in the C,
        # the sloping track in the T and the gap before the route number.
        path((10,601),(187,384),(390,384),(329,467),(245,467),
             (230,492),(261,492),(261,619),(17,619),(10,618,7,610,10,601))
        path((68,583),(201,417),(315,417),(301,440),(225,440),
             (165,528),(218,528),(218,583),value=0)
        path((288,619),(288,493),(335,493),(427,384),(562,384),
             (474,493),(401,493),(395,493,394,498,394,503),(394,619))
        path((412,619),(602,384),(799,384),(724,480),
             (716,491,714,493,699,493),(657,493),(554,619))
        path((829,384),(988,384),(988,619),(829,619))
        if key=='cq3':
            path((849,443),(850,376,970,382,968,454),(967,473,953,490,942,493),
                 (991,511,975,599,907,599),(873,599,847,583,845,552),
                 (870,550),(876,592,947,584,946,541),(944,514,922,505,892,508),
                 (892,485),(920,487,944,479,943,454),(942,414,883,410,875,447),value=0)
        else:
            path((849,456),(849,379,969,377,969,455),(969,518,895,519,875,573),
                 (970,573),(970,597),(845,597),(845,519,946,505,942,453),
                 (939,413,881,413,875,458),value=0)
    elif key in ('whsky','wht'):
        # Optics Valley Traffic Company. Four ribbons weave around a tilted aperture.
        path((26,438),(67,52,574,-148,873,163),(687,291),(457,151,191,223,26,438))
        if not _green:
            path((19,506),(67,430,192,311,353,284),(144,523,253,959,648,965),
                 (327,1071,17,840,19,506))
            path((716,401),(890,278),(990,427,999,641,880,776),(886,648,864,520,716,401))
        path((435,839),(601,813,718,714,800,567),(837,625,849,722,837,825),
             (743,933,556,944,435,839))
    elif key in ('szu1','szu2'):
        # Two open ribbons from the SND Tram nose, with the turn to the right.
        path((25,420),(44,471,154,537,236,564),(274,576,290,576,333,546),
             (472,454,622,410,786,356),(812,347,795,318,706,305),
             (803,297,913,349,806,384),(660,434,490,484,356,575),
             (294,617,260,612,214,592),(97,543,36,483,25,420))
        if not _green:
            path((227,490),(316,537,425,577,480,585),(494,587,509,581,531,567),
                 (632,501,793,462,920,430),(980,413,871,388,677,372),
                 (833,352,1134,417,918,465),(796,493,658,530,556,595),
                 (516,620,496,625,454,615),(346,584,267,541,227,490))
    elif key=='ha':
        # White prow wave. The crest curls back under the smaller upper peak.
        path((975,757),(760,705,729,754,572,755),(390,757,334,587,321,427),
             (479,405,520,580,691,569),(790,558,873,505,856,410),
             (846,354,779,319,710,300),(682,169,550,103,447,193),
             (388,246,356,273,270,312),(121,364,28,437,20,564),
             (5,776,279,887,563,850),(735,826,830,783,975,757))
        path((356,412),(413,377,458,275,539,303),
             (620,324,567,401,500,404),(426,394,415,418,356,412),value=0)
    elif key=='szlh':
        # Opposing S-shaped ribbons cut through the SZTRAM operator disc.
        oval(500,500,487,487)
        for sign in (-1,1):
            shape([(500+sign*x,500+sign*y) for x,y in _path(
                (-352,118),(-243,-99),(-208,-179,-151,-189,-73,-189),
                (448,-189),(458,-159),(134,-159),(56,-159,31,-141,1,-86),
                (-84,71),(-107,110,-132,118,-177,118))],0)
    elif key=='byd':
        # Launch livery: three tapered strokes preceding the 云轨 legend.
        path((24,498),(247,253,616,238,982,294),(680,294,334,362,24,498))
        path((10,540),(275,429,659,320,959,329),(633,395,252,612,10,540))
        path((165,597),(372,637,756,432,968,368),(662,600,454,796,165,597))
    elif key=='csm':
        path((128,473),(164,155,614,54,715,226),(762,358,363,552,128,473))
        path((59,530),(254,630,679,447,770,289),(804,340,842,393,862,448),
             (645,705,182,778,59,530))
        path((123,671),(392,802,769,593,908,496),(1037,674,445,1023,123,671))
    elif key=='khlrt':
        # CAF mark on first-generation Urbos front apron.
        path((460,336),(181,336),(-21,336,-47,580,146,580),(292,580),
             (367,512),(160,512),(56,512,73,404,175,404),(391,404))
        path((224,662),(541,336),(659,336),(659,662),(575,662),(575,581),
             (424,581),(339,662))
        path((492,513),(575,427),(575,513),value=0)
        path((694,662),(694,336),(985,336),(985,406),(779,406),
             (779,468),(921,468),(921,535),(779,535),(779,662))
    elif key=='hkt':
        # Modern operator symbol. Use on information panels, not on 120's headboard.
        oval(500,482,468,466)
        path((323,942),(344,178),(500,126),(656,178),(677,942),value=0)
        for k in range(3):
            x=354+k*101
            path((x,213),(x+89,213),(x+89,350),(x,350))
            path((x,503),(x+89,503),(x+89,623),(x,623))
        path((434,397),(566,397),(566,451),(434,451))
        oval(500,703,29,29)
        path((362,757),(442,794,558,794,638,757),(638,794),
             (590,826,410,826,362,794))
        path((326,951),(435,831),(565,831),(674,951),value=0)
    elif key=='hkt2':
        # Small gilt cartouche in the side inscription, simplified at decal scale.
        oval(500,470,262,329)
        oval(500,470,227,294,0)
        oval(500,470,175,231)
        oval(500,470,139,195,0)
        for s in (-1,1):
            shape([(500+s*x,y) for x,y in _path((0,70),(127,162),(0,196))])
            shape([(500+s*x,y) for x,y in _path((280,400),(367,191,596,319,358,431),
                   (315,398),(439,317,369,295,280,400))])
            shape([(500+s*x,y) for x,y in _path((292,418),(493,487,217,721,440,750),
                   (233,837,364,606,292,418))])
        path((43,837),(227,747,771,747,957,837),(924,914),
             (786,838,210,838,77,914))
        for i in range(8):
            a=tau*i/8
            shape([(500+151*cos(a+t),470+205*sin(a+t)) for t in (-.115,.115)]
                  +[(500,470)])
        oval(500,470,58,80)
        oval(500,470,27,38,0)
    elif key in ('dhlrt','tpyel'):
        # New Taipei Metro's operator tile, for the company-name panel.
        for offset in (0,553):
            shape([(x+offset,y) for x,y in _path((16,785),(191,375),
                   (244,264,333,213,433,210),(260,619),(221,709,120,781,16,785))])
        path((539,210),(315,633),(277,725,355,788,450,790),
             (647,361),(689,264,605,208,539,210))
    elif key in ('wu1','wu2'):
        # Wuhu Rail Transit. Central rail throat and the gap at six o'clock.
        for side in (-1,1):
            def stroke(start,*steps):
                shape([(500+side*x,y) for x,y in _path(start,*steps)])
            stroke((300,106),(590,325,542,909,73,990),(73,701),
                   (73,655,39,656,0,656),(0,553),(175,553,181,596,181,700),
                   (181,838),(392,742,478,445,304,249))
            stroke((80,9),(180,25,231,56,248,130),(295,550),
                   (295,629,260,657,212,689),(212,517,146,509,0,509),
                   (0,420),(169,420),(143,143),(77,120))
    elif key=='bs1':
        from PIL import ImageFont
        from .geometry import font_path
        font=ImageFont.truetype(str(font_path('bold')),round(n*.41))
        draw.text((n//2,n//2),'玲龙',font=font,fill=255,anchor='mm')
    result=Image.new('RGBA',(size,size),'#'+color)
    result.putalpha(mask.resize((size,size),Image.Resampling.LANCZOS))
    return result

def colour_mark(key,size):
    """Physical ink variants for print_panel. Other marks inherit the livery."""
    if key in ('whsky','wht'):
        # Two diagonally opposed cyan blades and two green blades.
        # Tint by part rather than painting a gradient across the entire ring.
        img=mark(key,'009cd7' if key=='whsky' else '7fd6fc',size)
        tint=mark(key,'00a787' if key=='whsky' else '2ad6b4',size,_green=True)
        return Image.composite(tint,img,tint.getchannel('A'))
    if key in ('szu1','szu2'):
        img=mark(key,'007db4',size)
        green=mark(key,'5e9624',size,_green=True)
        return Image.composite(green,img,green.getchannel('A'))
    if key=='szlh':
        # The livery can be champagne gold. The counters remain opaque white.
        n=size*2
        base=Image.new('RGBA',(n,n))
        ImageDraw.Draw(base).ellipse((n*.014,n*.014,n*.986,n*.986),fill='white')
        green=mark(key,'269238',n)
        return Image.alpha_composite(base,green).resize((size,size),Image.Resampling.LANCZOS)
    inks={'wu1':'006fb3','wu2':'006fb3','gzh':'ce1c2f','hkt2':'edca79','ha':'562d78'}
    if key in inks:return mark(key,inks[key],size)
    return None
