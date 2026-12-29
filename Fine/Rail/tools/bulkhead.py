"""Locomotive back wall fittings. Local +Z points into the driver's room."""
# SPDX-License-Identifier: AGPL-3.0-only
from math import sin,cos
from PIL import Image,ImageDraw
from detail.parts import I,end,relief,turned,bend,tile,uvpoint,label,screws

STEEL='b7c5c8'
INK='202932'


def _panel(title):
    card=Image.new('RGB',(288,60),'#263a46')
    dr=ImageDraw.Draw(card)
    dr.rectangle((3,3,284,56),outline='#9cb1b7',width=2)
    dr.rectangle((14,15,22,45),'#ffc65d')
    label(dr,150,28,title,29,'#f0f4ef',223)
    screws(dr,[(9,9),(278,9),(9,50),(278,50)],2)
    return card


def _band():
    card=Image.new('RGB',(102,160),'#eeeae4')
    dr=ImageDraw.Draw(card)
    dr.rectangle((0,0,101,49),'#b92624')
    label(dr,51,22,'灭火器',27,'#ffefee',89)
    label(dr,51,67,'干 粉',19,'#2d3440')
    for x in (21,51,81):
        dr.rounded_rectangle((x-12,86,x+12,111),4,fill='#155b6a')
        label(dr,x,97,'ABC'[(x-21)//30],17,'white')
    for y in range(119,151,7):
        dr.line((10,y,87 if y%2 else 69,y),'#566369',2)
    return card


def _first_aid():
    card=Image.new('RGB',(252,148),'#e7eeeb')
    dr=ImageDraw.Draw(card)
    dr.rounded_rectangle((5,5,246,142),8,outline='#468075',width=3)
    dr.rectangle((29,63,95,84),'#196656')
    dr.rectangle((51,41,72,106),'#196656')
    label(dr,166,57,'急救箱',34,'#205d59',122)
    label(dr,166,100,'FIRST AID',19,'#205d59',122)
    return card


def fittings(m,key,rear,d):
    def pt(x,y,z):
        return (d*x,y,d*(rear+z))
    def box(x,y,z,X,Y,Z,c):
        m.box(*pt(x,y,z),*pt(X,Y,Z),c,I)
    def badge(x,y,z,w,h,art,c=INK):
        relief(m,lambda u,v,t:pt(x+u,y+v,z+t),w,h,.009,.006,c,c,art=art)
    for s in (-1,1):
        legend='辅助电路' if s>0 else '柴油机控制' if key.startswith('df') else '牵引控制'
        badge(.862*s,2.661,.047,.428,.092,tile(m,'breakers',_panel,legend))
        for x in (.602,1.116):
            for y in (1.522,2.913):
                m.disc(pt(x*s,y,.051),(0,0,d),.009,INK,I,n=6)
        for row in range(2):
            y=2.085+.217*row
            for i in range(6):
                x=(.678+i*.072)*s
                box(x-.018,y+.112,.077,x+.018,y+.123,.081,'418472' if i not in (0,5) else 'd09542')
                box(x-.013,y+.054,.092,x+.013,y+.06,.095,'cedad9')
    for y in (1.406,2.662):
        box(-.386,y-.061,.021,-.34,y+.061,.045,STEEL)
        m.rod(pt(-.361,y-.069,.048),pt(-.361,y+.069,.048),.011,'78898a',I)
    # The signed pack places its credit above the handle, at y=2.056.
    badge(0,1.686,.035,.46,.095,tile(m,'breakers',_panel,'机械间  ·  随手关门'))
    box(.604,1.055,.001,1.113,1.356,.107,'62767d')
    badge(.859,1.207,.106,.49,.284,tile(m,'first_aid',_first_aid))
    for x in (.697,1.02):box(x-.031,1.334,.081,x+.031,1.369,.122,STEEL)

    # A retained fire bottle, curved printed band, handle, gauge and hose.
    # Keep within the 205 mm return behind the driver's door.
    x,z=-.874,.126
    red='c32b28'
    box(x-.102,1.006,0,x+.102,1.044,.203,'42525c')
    turned(m,pt(x,1.039,z),(0,1,0),
           [(0,.064,INK),(.008,.074,INK),(.028,.074,'7c191d'),(.041,.071,red),
            (.421,.071,red),(.445,.066,red),(.467,.05,red),(.477,.027,'ac2728'),
            (.486,.023,'962229'),(.519,.024,'ba9661')],segments=16)
    art=tile(m,'fire',_band)
    for i in range(8):
        tex=[(i/8,0),(i/8,1),((i+1)/8,1),((i+1)/8,0)]
        points=[pt(x+.072*sin((u-.5)*1.95),1.422-.199*v,z+.072*cos((u-.5)*1.95))
                for u,v in tex]
        m.face(points,None,I,uv=[uvpoint(art,u,v) for u,v in tex])
    for y in (1.153,1.445):
        box(x-.043,y-.018,0,x+.043,y+.018,.065,'53616b')
        turned(m,pt(x,y,z),(0,1,0),[(-.012,.075,'435763'),(.012,.075,'67787c')],caps=False)
        box(x-.026,y-.016,.198,x+.026,y+.016,.203,STEEL)
    for y in (1.554,1.586): box(x-.015,y-.008,z-.013,x+.126,y+.007,z+.013,INK)
    box(x-.021,1.543,z-.015,x+.018,1.589,z+.014,'9a7745')
    m.rod(pt(x,1.544,z+.014),pt(x,1.544,z+.054),.022,'535f66',I,n=12)
    m.disc(pt(x,1.544,z+.055),(0,0,d),.017,'e7e0bd',I)
    m.rod(pt(x,1.544,z+.056),pt(x-.008,1.553,z+.056),.002,INK,I,n=6)
    bend(m,[pt(x+u,y,z) for u,y in ((-.022,1.54),(-.077,1.543),(-.114,1.52),
          (-.126,1.48),(-.124,1.382),(-.108,1.23),(-.095,1.176))],.009,INK)
    m.rod(pt(x-.109,1.246,z),pt(x-.093,1.151,z),.016,'36414b',I)
