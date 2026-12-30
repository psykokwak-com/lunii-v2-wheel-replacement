# Contrôle indépendant : reconstruit la connectivité à partir du cuivre seul, sans lire les noms de nets.
import pcbnew as P,sys
b=P.LoadBoard(sys.argv[1]); it=[]
for f in b.GetFootprints():
    for p in f.Pads():
        for l in(P.F_Cu,P.B_Cu):
            if p.IsOnLayer(l): it.append((f.GetReference()+'.'+p.GetNumber(),l,p.GetEffectivePolygon(l,P.ERROR_INSIDE),p.GetAttribute()==P.PAD_ATTRIB_PTH))
for k,t in enumerate(b.GetTracks()):
    v=t.GetClass()=='PCB_VIA'
    for l in(P.F_Cu,P.B_Cu):
        if v or t.GetLayer()==l:
            s=P.SHAPE_POLY_SET(); t.TransformShapeToPolygon(s,l,0,1000,P.ERROR_INSIDE); it.append((f'#{k}',l,s,v))
for z in b.Zones():
    l=z.GetLayer(); s=z.GetFilledPolysList(l)
    for o in range(s.OutlineCount()):
        q=P.SHAPE_POLY_SET(s.Outline(o))
        for h in range(s.HoleCount(o)): q.AddHole(s.Hole(o,h))
        it.append((f'Z{l}.{o}',l,q,False))
par=list(range(len(it)))
def fd(a):
    while par[a]!=a: a=par[a]
    return a
byname={}
for i,(n,l,s,th) in enumerate(it):
    if th: 
        if n in byname: par[fd(i)]=fd(byname[n])
        byname[n]=i
for i in range(len(it)):
    for j in range(i):
        if it[i][1]==it[j][1] and fd(i)!=fd(j) and it[i][2].BBox().Intersects(it[j][2].BBox()):
            q=P.SHAPE_POLY_SET(it[i][2]); q.BooleanIntersection(it[j][2])
            if q.Area()>0: par[fd(i)]=fd(j)
g={}
for i,(n,*_) in enumerate(it):
    if n[0] in 'URCJS': g.setdefault(fd(i),set()).add(n)
got={frozenset(v) for v in g.values()}
exp='''J1.1 R1.1|R1.2 JP1.1|JP1.2 U1.1 R2.1 C1.2|JP1.3 J3.2|J1.2 U1.14 C1.1 SW1.2 SW2.2 J3.6|U1.2 SW2.1|U1.3 SW1.1|U1.4 R2.2 R7.2|R7.1 J3.5|U1.7 R8.2|R8.1 J3.4|U1.8 R10.2|R10.1 J3.1|U1.9 R9.2|R9.1 J3.3|U1.13 R3.1|R3.2 J1.3|U1.12 R4.1|R4.2 J1.4|U1.11 R5.1|R5.2 J1.5|U1.10 R6.1|R6.2 J1.6|U1.5|U1.6'''
exp={frozenset(x.split()) for x in exp.split('|')}
print('netlist cuivre conforme' if got==exp else ('ECART',[sorted(x) for x in got-exp],[sorted(x) for x in exp-got]),len(got),'groupes')
