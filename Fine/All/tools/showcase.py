"""Render the maker plates and README contact sheets from the released ZIP.

EGL is required. Pass --comparisons after gallery.py --steps compare to
compose the contact sheets from exactly the same paired camera views.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from argparse import ArgumentParser
from pathlib import Path
from PIL import Image
from compare import FINE, RELEASE, Inspector, PRESETS

PLATES={
    'plate-cr400af':('cn_cr400af_head',(-.119,2.422,7.176),(.003,1.828,7.812),81),
    'plate-tw700t':('cn_tw700t_head',(.129,2.406,6.816),(.004,1.844,7.444),83),
    'plate-hkt':('curban_hkt_single',(.185,2.41,3.043),(.022,1.796,3.649),85),
    'interior-cr400af':('cn_cr400af_mid',(-.019,2.511,-3.807),(.834,2.838,-4.111),83),
    'interior-bj1':('cmetro_bj1_mid',(.869,2.616,.157),(1.278,2.896,-.015),101),
    'interior-tp381':('cmetro_tp381_mid',(-.881,2.579,1.482),(-1.339,2.877,1.308),99),
    'interior-tpbr':('curban_tpbr_mid',(.663,2.491,-5.664),(1.051,2.529,-6.454),85),
}
CONTACTS={
    'preview':(('Rail','af'),('Metro','shanghai'),('Urban','mag'),
               ('Rail','driver'),('Rail','economy'),('Metro','grab'),
               ('Urban','wood'),('Metro','axle'),('Urban','tram')),
    'before-after':(('Rail','hx'),('Rail','club'),('Metro','beijing'),('Urban','cab'))
}


def compose(root,out):
    for name,items in CONTACTS.items():
        versions=('old','new') if name=='before-after' else ('new',)
        width,cols=(850,2) if len(versions)==2 else (672,3)
        h=round(width*19/32)
        gap=6
        rows=len(items)*len(versions)//cols
        sheet=Image.new('RGB',(cols*(width+gap)-gap,rows*(h+gap)-gap),'#101d29')
        i=0
        for series,view in items:
            for version in versions:
                with Image.open(root/series/'gallery'/'compare'/f'{view}-{version}.jpg') as photo:
                    data=photo.resize((width,h),Image.Resampling.LANCZOS)
                sheet.paste(data,((i%cols)*(width+gap),(i//cols)*(h+gap)))
                i+=1
        sheet.save(out/(name+'.jpg'),quality=95,subsampling=0,optimize=True)


def main():
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('--pack',type=Path,default=RELEASE)
    cli.add_argument('--out',type=Path,default=FINE.parent/'docs')
    cli.add_argument('--comparisons',type=Path,help='Fine directory containing completed comparisons')
    args=cli.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    r=Inspector(args.pack)
    print('Renderer:',r.ctx.info['GL_RENDERER'],flush=True)
    for name,(ident,eye,target,hfov) in PLATES.items():
        car=r.cars[ident]
        r.message(*PRESETS.get(ident.split('_')[1],('','','')),car=car)
        image=r.frame(r.car(car),eye,target,hfov,1440,810,2,True)
        image.save(args.out/(name+'.jpg'),quality=96,subsampling=0,optimize=True)
    r.z.close()
    r.ctx.release()
    if args.comparisons:compose(args.comparisons,args.out)


if __name__=='__main__':main()
