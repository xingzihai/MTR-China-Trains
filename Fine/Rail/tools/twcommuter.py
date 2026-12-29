"""Horizontal section lofts, a smile fascia, real windows and equipment wells."""
from math import sin,cos,pi,sqrt
from coaches import W,I,side,window,wall,stripe,INOX,CHROME
from crh1a import _pchip
from mesh import unit,add,mul
from detail.parts import bend

def shell(m,root,end,green,serial):
    # Y, half beam, centre setback, cheek setback. At the transition to the
    # roof the outline follows the same crown stations as the passenger bay.
    levels=[(.455,1.11,.50,1.14),(.54,1.243,.31,1.08),(.72,1.344,.16,.995),(.91,W,.091,.98),
            (1.17,W,.014,.975),(1.30,W,.004,.995),(1.60,W,.011,1.04),(1.91,W,.066,1.07),
            (2.16,W,.14,1.16),(2.52,W,.296,1.30),(2.88,W,.50,1.46),(3.09,W,.638,1.576),
            (3.175,1.417,.688,1.626),(3.322,1.38,.827,1.715),(3.454,1.281,1.047,1.883),
            (3.54,1.116,1.294,2.0),(3.582,.87,1.453,2.10),(3.608,.51,1.664,2.19),(3.616,0,2.18,2.26)]
    if not green:
        levels=[(y,w,n+.035*max(0,y-2),a-.15) for y,w,n,a in levels]
    heights=sorted(set([a[0] for a in levels]+[.53,.65,.83,1.008,1.105,1.208,1.38,1.455,1.538,1.65,1.72,1.755,1.83,1.86,1.95,2.07,2.14,2.19,2.27,2.38,2.48,2.56,2.62,2.69,2.78,2.93,3.,3.02,3.065,3.25,3.34,3.42]))
    # Skin and glazing share exactly the same sill curve. Extra stations
    # resolve the small elliptical corners without stepping into the A pillar.
    heights=sorted(set(heights+[2.074,2.085,2.106,2.163,2.858,
                                2.896,2.941,2.972,2.997,3.013,3.018]))
    profiles={round(row[0],4):row[1:] for row in _pchip(levels,heights)}
    # Parameter is the sine of an elliptical half-angle. Small offsets in the
    # height coordinate let the fascia band and glass sill curl around the cheeks.
    def depth(u,y):
        _,n,a=profiles[round(y,4)]
        return n+(a-n)*(1-sqrt(max(0.,1-u*u)))**(1.13 if green else 1.38)
    def pt(s,u,y,d=0):
        w,n,a=profiles[round(y,4)]
        arc=min(1,max(0,(y-.72)/.49),max(0,(2.52-y)/.82))
        lift=(.40 if green else .47)*u**2.78*arc
        aft=depth(u,y)+lift*.119
        return (s*u*w,y+lift,end-aft+d)
    def skin(s,u,h,d=0.):
        if 1.95<h<3.09 and u<.866:
            a=min(3.02,max(2.07,h))
            r=max(0,1-min(a-2.07,3.02-a)/.151)
            half=.783-.17*(a-2.54)**2-.119*(1-sqrt(max(0,1-r*r)))
            strength=min(1,(h-1.95)/.12,(3.09-h)/.07)
            u+=(half-.792)*strength*min(u/.792,(.866-u)/.074)
        return pt(s,u,h,d)
    def patch(s,u,v,y,Y,c,d=.0,g='body'):
        p=[skin(s,t,h,d) for t,h in [(u,y),(v,y),(v,Y),(u,Y)]]
        m.face(p,c,g,(s*.54,.4 if y>1.28 else -.38,1))
    U=[0,.04,.104,.18,.22,.27,.35,.427,.49,.556,.63,.679,.729,.761,.792,.817,.844,.866,.884,.913,.939,.955,.971,.983,.991,.996,.999,1.]
    silver='cbd1d4' if green else 'bec9d0'
    dark='17222e' if green else '11438c'
    accent='87c844' if green else 'ffcc36'
    for s in [-1,1]:
        for y,Y in zip(heights,heights[1:]):
            w,n,a=profiles[y]
            w2,n2,a2=profiles[Y]
            def belt_edge(h):
                return (.9 if green else .866)-max(0,h-2.45)*.122-max(0,1.72-h)*.29
            for j,(u,v) in enumerate(zip(U,U[1:])):
                mask=(.90 if green else .866)-max(0, y-2.45)*.122-max(0,1.72-y)*.29
                if 2.07<=y<3.02 and v<=.792:
                    patch(s,u,v,y,Y,'1c3c529a' if green else '263e5297',0,'glass')
                    patch(s,u,v,y,Y,'97bad12a',-.012,'glass')
                    continue
                c=silver
                if y<.91:c='646f7b' if green else '476078'
                elif y<(1.105 if green else 1.17):c='b9c2c6' if green else '19559d'
                elif y<(1.30 if green else 1.38):c=accent
                elif v<=mask and y<(3.42 if green else 3.34):
                    c=dark
                    if 1.95<=y<3.09 and u<.844:c='091723'
                elif y>=3.454:c='8795a4'
                if y>=(1.30 if green else 1.38) and y<(3.42 if green else 3.34) and u<max(mask,belt_edge(Y)) and v>min(mask,belt_edge(Y)):
                    f=max(u,min(v,mask));t=max(u,min(v,belt_edge(Y)))
                    m.face([skin(s,u,y),skin(s,f,y),skin(s,t,Y),skin(s,u,Y)],dark,normal=(s,.15,1))
                    m.face([skin(s,f,y),skin(s,v,y),skin(s,v,Y),skin(s,t,Y)],silver,normal=(s,.15,1))
                else:patch(s,u,v,y,Y,c)
            # True side window between the pillars, tapering with the brow.
            a0=pt(s,1,y);a1=pt(s,1,Y)
            x1=s*W
            if 2.14<=y<2.93:
                def corner(h):
                    f=max(0,1-min(h-2.14,2.93-h)/.081)
                    return .084*(1-sqrt(max(0,1-f*f)))
                q0=(x1,y,root+.37+corner(y));q1=(x1,Y,root+.37+corner(Y))
                q2=(x1,y,a0[2]-.135-corner(y));q3=(x1,Y,a1[2]-.135-corner(Y))
                m.face([(x1,y,root),q0,q1,(x1,Y,root)],dark,'body',(s,0,0))
                m.face([q0,q2,q3,q1],'1f395494','glass',(s,0,0))
                m.face([q2,a0,a1,q3],dark,'body',(s,0,0))
            else:
                outer=silver if y>=.91 else '607383'
                if y<.91: w,w2=W,W
                m.face([(s*w,y,root),a0,a1,(s*w2,Y,root)],outer,normal=(s,.24,0))
        # Pressed trim outside, elastomer lip on the cab side of the glass.
        for shift,radius,c,g in ((.005,.014,'25323d','body'),(-.014,.013,'202933',I)):
            path=([skin(s,u,2.07,shift) for u in U if u<.792]+
                  [skin(s,.792,h,shift) for h in heights if 2.07<=h<=3.02]+
                  [skin(s,u,3.02,shift) for u in reversed(U) if u<.792])
            bend(m,path,radius,c,g,7)
        # Side steps, access doors, handrails, stripe returns.
        for y,Y,c in ([(1.495,1.734,accent),(1.734,1.78,'3f6343')] if green else [(1.37,1.65,'174e94'),(1.65,1.785,accent),(1.785,1.83,'174e94'),(2.93,3.045,dark)]):
            far=(end-.98 if green else end-.91) if y<2.5 else end-1.31
            stripe(m,s,root,far,y,Y,c,W+.003)
        for z in [root+.115,root+1.007]:
            stripe(m,s,z,z+.018,1.026,3.025,'343f47',W+.009)
        stripe(m,s,root+.106,root+1.037,1.007,1.035,'49515c',W+.014)
        stripe(m,s,root+.106,root+1.037,3.004,3.026,'45525e',W+.013)
        m.box(s*1.425,1.751,root+.194,s*1.453,1.79,root+.393,'31393f')
        m.box(s*1.417,.866,root+.13,s*1.475,.918,root+1.01,INOX)
        m.rod((s*1.446,1.22,root+.056),(s*1.446,2.01,root+.056),.017,CHROME)
        m.box(s*1.415,2.13,root+.989,s*1.429,2.97,root+1.038,'202b39')
        m.box(s*1.414,2.094,root+.27,s*1.439,2.175,end-1.38,'17232d')
        m.box(s*1.414,2.858,root+.27,s*1.441,2.973,end-1.46,'17232d')
        # Compartment roof and exposed coupling apron.
        m.box(0,3.341,root,s*1.17,3.41,end-1.84,'b8bfc5',I)
        m.box(0,.857,root,s*1.18,.91,end-1.05,'374253')
        m.box(s*.67,.485,end-1.17,s*1.17,.74,end-.31,'4e5b63')
        # Wiper articulated above direct sightline.
        v=pt(s,.64,2.07,.043);q=pt(s,.462,2.93,.043)
        m.rod(v,q,.016,'141f2b')
        m.rod(pt(s,.564,2.38,.067),pt(s,.411,3.,.067),.014,'292e30')
        # Recessed paired lamps in an angled bank, oxide-red marker behind.
        for j,(u,y) in enumerate([(.575,1.65),(.728,1.72),(.845,1.755)]):
            p=pt(s,u,y,.019)
            N=unit((s*.69*u,.095,1))
            rr=.105 if j<2 else .068
            if green:rr*=.83
            for r,o,c,g in [(1.33,.0,'112231','body'),(1.125,.021,'bdcbd3','body'),(1,.028,'202939','body'),(.831,.033,'e3eef4' if j<2 else 'a02d2b','body'),(.69,.042,'fff9df' if j<2 else 'ff2113','headlight' if j<2 else 'taillight')]:
                m.disc(add(p,mul(N,o)),N,r*rr,c,g,14)
        for y in [.65,.72,.83]:
            for u,v in zip(U[5:15],U[6:16]):
                a,b=pt(s,u,y,.03),pt(s,v,y,.03)
                m.rod(a,b,.017,'34434c',n=4)
    # Destination display, service number and coupler in front of the apron.
    def board(y,Y,w,text,fg,bg,g='body',x=0):
        q=[]
        for X,H in [(x-w,y),(x+w,y),(x+w,Y),(x-w,Y)]:
            q.append((X,H,end-depth(0,H)+.04))
        for a,b in zip(q,q[1:]+q[:1]):
            m.face([a,b,add(b,(0,0,-.235)),add(a,(0,0,-.235))],'172633','body',((a[0]+b[0]),a[1]+b[1]-y-Y,.12))
        m.label([q[3],q[0],q[1],q[2]],text,fg,bg,g)
    board(3.065,3.322,.585,'區間   基隆' if green else '區間   新竹','ffd856' if not green else '9eff89','13232a','light')
    board(1.65,1.86,.352,'EMU900' if green else 'EMU800','e8ecf0',dark)
    m.box(-.398,.413,end-.46,.398,.888,end-.226,'202932')
    m.box(-.233,.573,end-.28,.233,.783,end-.038,'36434c')
    m.box(-.27,.602,end-.127,.27,.818,end-.053,'585e60')
    for x in [-.14,.14]:m.disc((x,.701,end-.043),(0,0,1),.064,'202631')
