"""Lunii V2 - module 2 boutons a la place de la molette. Cotes en mm.
z=0 : dessous de la collerette de la molette d'origine. X vers la touche droite, Y vers le haut du module (cote cavalier).

Usage : python parts.py [dossier_de_sortie]     (par defaut : le dossier de ce script)
Cree stl/*.stl, assembly.step et preview.png, seulement si aucun controle n'echoue.
Dependance : pip install cadquery"""
import cadquery as cq, sys, itertools, os
OUT=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.abspath(__file__))
# --- cotes a ajuster ---
D_BAS=42.56; D_HAUT=41.22; JEU=.1            # molette d'origine mesuree (conique) ; jeu au rayon
SURCOTE=.25                                 # ajoute au rayon exterieur du corps sur toute la hauteur (essai du 30/12/2026 : +0,5 mm au diametre)
R_COLL=22.75+SURCOTE; E_COLL=1.5      # molette modelisee : R 21,5 / 22,75 / 1,5
H_TOTAL=31.0                                # hauteur de la molette
H_PIED=4.0                                  # jeu collerette -> carte Lunii (2,5 au depart, +1,5 apres essai)
JEU_TOUCHE=.5                               # jeu des touches dans le couvercle, cote arrondi
JEU_BARRE=-.1                               # cote barre centrale : negatif, la touche se place un peu vers l'exterieur ; jeu total = JEU_TOUCHE+JEU_BARRE = 0,4
JEU_HAUT=.2                                 # jeu vertical en plus, pour ne jamais precomprimer les poussoirs
H_CAV=9.5                                   # hauteur prevue pour le cavalier de JP1, au-dessus du PCB
SAILLIE=1.0                                 # depassement des ergots au-dela de la collerette
L_ERGOT=3.0; H_ERGOT=3.0                    # ergots anti-rotation, a 3 h et 9 h
L_ENC=3.4; H_ENC=3.3                        # encoches correspondantes dans le tube de la facade
# --- cotes derivees ---
Z_COUV=H_TOTAL-.8; Z_CB=Z_COUV-2.0          # dessus / dessous du couvercle
Z_KEY=Z_CB-1.2; Z_BUTEE=Z_KEY-.5            # dessous touche / butee
Z_PCB=Z_KEY-.1-9.5; Z_PB=Z_PCB-1.6          # dessus / dessous du PCB (poussoirs H 9,5)
PIL=[(0,17),(0,-17)]; VIS=[(-13,-10.2),(13,-10.2)]
PIEDS=[(10.8,-14.6),(13.2,12.0),(-13.6,9.3),(-12.6,-12.6)]  # zones sans composant, relevees sur photo du 22/12/2026
cyl=lambda r,z0,z1,p=(0,0):cq.Workplane('XY',origin=(p[0],p[1],z0)).circle(r).extrude(z1-z0)
box=lambda x0,x1,y0,y1,z0,z1:cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
# corps
def R(z): return D_BAS/2-JEU+SURCOTE-(D_BAS-D_HAUT)/2*max(0,z-E_COLL)/(H_TOTAL-E_COLL)
def cone(z0,z1,d=0): return cq.Workplane('XY',origin=(0,0,z0)).circle(R(z0)+d).workplane(offset=z1-z0).circle(R(z1)+d).loft()
R_PASS=18.75; R_HAUT=19.35; R_TOUCHE=18.2   # passage du PCB (R 18,5) / logement des touches / collerette des touches (plus petite que R_PASS - JEU_TOUCHE : ne peut pas s'accrocher au rebord)
ext=cone(E_COLL,Z_CB).union(cyl(R(0),0,E_COLL)); c=ext.union(cyl(R_COLL,0,E_COLL))
c=c.cut(cyl(R_PASS,-1,Z_BUTEE)).cut(cyl(R_HAUT,Z_BUTEE,Z_CB+1))
led=cyl(18.95,Z_PB-2.8,Z_PB).cut(cyl(17.3,Z_PB-1.2,Z_PB+1)).cut(cq.Workplane('XY',origin=(0,0,Z_PB-2.8)).circle(18.9).workplane(offset=1.6).circle(17.3).loft())
c=c.union(led)
for p in PIL: c=c.union(cyl(2.8,0,Z_CB,p).union(box(-2.8,2.8,min(p[1],p[1]*1.2),max(p[1],p[1]*1.2),0,Z_CB)).intersect(ext))
for p in VIS: c=c.union(cyl(3.2,0,Z_PB,p).intersect(ext))
for p in PIEDS: c=c.union(cyl(3.4,0,8,p).intersect(ext))
for p in PIL: c=c.cut(cyl(.85,Z_CB-9,Z_CB+1,p))
for p in VIS: c=c.cut(cyl(.85,Z_PB-7,Z_PB+1,p))
for p in PIEDS: c=c.cut(cyl(2.08,-1,6,p))
def ergot():
    r=R_COLL+SAILLIE; h=E_COLL+H_ERGOT                 # dessous a 45 deg : pas de support, et du degagement au-dessus de J6
    e=box(20,26,-L_ERGOT/2,L_ERGOT/2,0,h).intersect(cyl(r,-1,10)).edges('>Z').chamfer(.4)
    return e.intersect(cq.Workplane('XY').circle(R_COLL-.02).workplane(offset=6).circle(R_COLL-.02+6).loft())
for s in(1,-1): c=c.union(ergot() if s>0 else ergot().rotate((0,0,0),(0,0,1),180))
# gabarit de limage : bouchon dans le tube, plateau pose sur son bord, canal traversant pour la lime
gab=cq.Workplane('XY').circle(R(0)-.05).workplane(offset=12).circle(R(12)-.05).loft().union(cyl(26,0,2.5).union(box(-16,16,0,27,0,2.5)))
gab=gab.cut(cyl(17,2.5+H_ENC+2.5,13)).cut(box(-30,30,-L_ENC/2,L_ENC/2,-1,2.5+H_ENC))
gab=gab.cut(cq.Workplane('XY',origin=(0,0,-1)).polyline([(-4,19),(4,19),(0,25)]).close().extrude(1.6))
# pied (x4)
pied=cyl(2.8,-H_PIED,0).union(cyl(2.0,0,5.7)).faces('>Z').chamfer(.4)
# touche (x2, identiques) : la gauche est la droite tournee d'un demi-tour. La butee est le fond de course du poussoir.
def lune(r,x,z0,z1): return cyl(r,z0,z1).intersect(box(x,30,-30,30,z0,z1))
def touche():
    z=Z_KEY+JEU_HAUT
    col=lune(R_TOUCHE,1.6,z,Z_CB)
    for s in(1,-1):
        col=col.cut(cyl(3.7,z-1,Z_CB+1,(0,s*17)))                                  # plots du couvercle
        col=col.cut(box(0,4.5,min(s*5.6,s*20),max(s*5.6,s*20),z-1,Z_CB+1))         # au-dessus de JP1 et de J3
    col=col.faces('<Z').edges().chamfer(.3)                                        # efface le bourrelet de 1re couche
    XI=3.4+JEU_BARRE
    k=lune(16.8-JEU_TOUCHE,XI,Z_CB,H_TOTAL).faces('>Z').edges().chamfer(.6)
    d=4.5-XI                                                                       # pente a 45 deg : pas de surplomb au-dessus du degagement
    pente=cq.Workplane('XZ',origin=(0,30,0)).polyline([(XI-1,Z_CB-1),(4.5+1,Z_CB-1),(4.5,Z_CB),(XI,Z_CB+d),(XI-1,Z_CB+d)]).close().extrude(60)
    k=k.cut(pente.cut(box(-1,9,-5.6,5.6,Z_CB-2,Z_CB+3)))
    for s in(1,-1): k=k.cut(cyl(3.7,Z_CB-1,H_TOTAL+1,(0,s*17)))
    k=k.union(col)
    return k.cut(cq.Workplane('XY',origin=(0,0,H_TOTAL-.6)).polyline([(8,-4.2),(8,4.2),(13.5,0)]).close().extrude(2))
kd0=touche(); kd=kd0.translate(((JEU_TOUCHE-JEU_BARRE)/2,0,0))   # kd0 : piece ; kd : piece centree dans son logement
kg=kd.rotate((0,0,0),(0,0,1),180)
# couvercle
cv=cone(Z_CB,Z_COUV).faces('>Z').edges().chamfer(.5)
for s in(1,-1):
    o=lune(16.8,3.4,Z_CB-1,Z_COUV+1); cv=cv.cut(o if s>0 else o.mirror('YZ'))
for p in PIL: cv=cv.cut(cyl(1.15,Z_CB-1,Z_COUV+1,p)).cut(cyl(2.0,Z_COUV-1.1,Z_COUV+1,p))   # logement plat : meme vis M2x6 tete ronde que le PCB
# PCB et composants (volumes de controle)
pcb=cyl(18.5,Z_PB,Z_PCB)
for s in(1,-1): pcb=pcb.cut(box(-3.3,3.3,min(s*13.8,s*20),max(s*13.8,s*20),Z_PB-1,Z_PCB+1))
for p in VIS: pcb=pcb.cut(cyl(1.1,Z_PB-1,Z_PCB+1,p))
sw=lambda x:box(x-3,x+3,-3,3,Z_PCB,Z_PCB+3.6).union(cyl(1.75,Z_PCB+3.6,Z_PCB+9.5,(x,0)))
comp=sw(10.5).union(sw(-10.5)).union(box(-3.85,3.85,6.4,9.0,Z_PCB,Z_PCB+8.7)).union(box(-3.85,3.85,-12.1,-6.9,Z_PCB,Z_PCB+8.6))
comp=comp.union(box(-2,2,-4.1,4.7,Z_PCB,Z_PCB+1.75))
pins=box(-7.0,7.0,9.1,13.6,Z_PB-8,Z_PB).union(box(-5.7,5.7,10.4,12.6,Z_PB-13,Z_PB-8))  # JST PH + fiche + depart des fils
pins=pins.union(box(-3.5,3.5,-11.7,-7.3,Z_PB-3,Z_PB)).union(box(-3.5,3.5,6.8,8.6,Z_PB-3,Z_PB))
for x in(-13.75,-7.25,7.25,13.75):
    for y in(-2.25,2.25): pins=pins.union(cyl(.9,Z_PB-2,Z_PB,(x,y)))
cav=box(-1.35,3.9,6.35,9.05,Z_PCB+2.5,Z_PCB+H_CAV)   # cavalier sur RUN
cav=cav.union(cav.mirror('YZ'))                          # et sur PROG
comp=comp.cut(cav).union(box(-6,6,10.9,12.9,Z_PCB,Z_PCB+2.5))   # soudures du JST
tetes=cyl(1.95,Z_PCB,Z_PCB+1.6,VIS[0]).union(cyl(1.95,Z_PCB,Z_PCB+1.6,VIS[1]))
tc=cyl(1.75,Z_COUV-1.1,Z_COUV+.1,PIL[0]).union(cyl(1.75,Z_COUV-1.1,Z_COUV+.1,PIL[1]))   # tetes des vis du couvercle
P={'tetes_couv':tc,'corps':c,'couvercle':cv,'touche_droite':kd,'touche_gauche':kg,'pcb':pcb,'composants':comp,'cavalier':cav,'broches':pins,'tetes_vis':tetes}
for i,p in enumerate(PIEDS): P['pied%d'%i]=pied.translate((p[0],p[1],0))
bad=0
for (a,x),(b,y) in itertools.combinations(P.items(),2):
    v=x.intersect(y).val(); v=0 if v is None else v.Volume()
    if v>.001: bad+=1; print('INTERFERENCE',a,b,round(v,3))
for n in('touche_droite','touche_gauche'):
    e=P[n].translate((0,0,-.5))
    for m in('corps','pcb','couvercle'):
        v=e.intersect(P[m]).val(); v=0 if v is None else v.Volume()
        if v>.001: bad+=1; print('INTERFERENCE touche enfoncee',n,m,round(v,3))
    h=e.intersect(comp.union(cav).cut(sw(10.5)).cut(sw(-10.5))).val(); h=0 if h is None else h.Volume()
    if h>.001: bad+=1;print('INTERFERENCE touche/barrettes',h)
# tube de facade suppose (rayon interieur non mesure) : montage et blocage
for ri in(.25,.6):   # jeu radial suppose autour de la molette d'origine (mesuree, sans SURCOTE)
    tube=cyl(23.5,E_COLL,28).cut(cone(E_COLL,29,JEU+ri-SURCOTE)).cut(cyl(R(0)+JEU+ri-SURCOTE,0,E_COLL+.01))
    for s in(1,-1): tube=tube.cut(box(min(s*20,s*26),max(s*20,s*26),-L_ENC/2,L_ENC/2,0,E_COLL+H_ENC))
    def vol(a): 
        q=c.rotate((0,0,0),(0,0,1),a).intersect(tube).val(); return 0 if q is None else q.Volume()
    v=[round(vol(a),3) for a in(0,.4,-.4,1.5,-1.5,10)]; print('tube conique, jeu',ri,'collision a 0/+-0,4/+-1,5/10 deg :',v)
    if max(v[:3])>.001 or min(v[3:])<=.001: bad+=1;print('BLOCAGE INCORRECT')
for z in(2,15,26.4,27,28.1): print('z %.1f : R ext %.2f, paroi %.2f'%(z,R(z),R(z)-(R_PASS if z<Z_BUTEE else R_HAUT)))
print('interferences:',bad)
P2=dict(P,gabarit=gab)
for n in('corps','couvercle','touche_droite','touche_gauche','gabarit'):
    s=P2[n].val(); print(n,'solides',len(P2[n].solids().vals()),'valide',s.isValid(),'dim',[round(q,2) for q in(s.BoundingBox().xlen,s.BoundingBox().ylen,s.BoundingBox().zlen)]);continue
    s=P[n].val(); print(n,'solides',len(P[n].solids().vals()),'valide',s.isValid(),'vol %.0f mm3'%s.Volume(),'dim',[round(q,2) for q in(s.BoundingBox().xlen,s.BoundingBox().ylen,s.BoundingBox().zlen)])
print('Z: PCB %.1f-%.1f barrettes %.1f touche %.1f butee %.1f couvercle %.1f-%.1f'%(Z_PB,Z_PCB,Z_PCB+8.7,Z_KEY,Z_BUTEE,Z_CB,Z_COUV))
if bad==0:
    os.makedirs(f'{OUT}/stl',exist_ok=True)
    for n,q in {'0_filing_jig':gab,'1_body':c,'2_cover':cv,'3_key_x2':kd0,'4_foot_x4':pied}.items():
        z=q.val().BoundingBox().zmin; cq.exporters.export(q.translate((0,0,-z)),f'{OUT}/stl/{n}.stl',tolerance=.02,angularTolerance=.1)
    A=cq.Assembly()
    col={'corps':(.93,.93,.91),'couvercle':(.93,.93,.91),'touche_droite':(.82,.09,.09),'touche_gauche':(.82,.09,.09),'pcb':(.05,.35,.15),'composants':(.15,.15,.15),'broches':(.7,.7,.7),'cavalier':(1,.85,.3),'tetes_vis':(.6,.6,.6),'tetes_couv':(.6,.6,.6)}
    for n,q in P.items(): A.add(q,name=n,color=cq.Color(*col.get(n,(.93,.93,.91))))
    A.export(f'{OUT}/assembly.step')
    # rendu
    import vtk
    ren=vtk.vtkRenderer();ren.SetBackground(.80,.84,.89)
    def add(q,cl,dx,dz,cut=None):
        if cut is not None:q=q.intersect(cut)
        vs,ts=q.val().tessellate(.05,.15) if len(q.vals())==1 else cq.Compound.makeCompound(q.vals()).tessellate(.05,.15)
        pd=vtk.vtkPolyData();pt=vtk.vtkPoints();ca=vtk.vtkCellArray()
        for v in vs:pt.InsertNextPoint(v.x+dx,v.y,v.z+dz)
        for t in ts:
            ca.InsertNextCell(3)
            for i in t:ca.InsertCellPoint(i)
        pd.SetPoints(pt);pd.SetPolys(ca);n=vtk.vtkPolyDataNormals();n.SetInputData(pd);n.SplittingOn();n.SetFeatureAngle(25);m=vtk.vtkPolyDataMapper();m.SetInputConnection(n.GetOutputPort());m.ScalarVisibilityOff();a=vtk.vtkActor();a.SetMapper(m);a.GetProperty().SetColor(*cl);ren.AddActor(a)
    half=box(-60,60,0,60,-60,60)
    for n,q in P.items():
        cl=col.get(n,(.93,.93,.91)); add(q,cl,-60,0)
        try:add(q,cl,0,0,half)
        except Exception:pass
        add(q,cl,62,{'couvercle':34,'tetes_couv':40,'touche_droite':22,'touche_gauche':22,'pcb':10,'composants':10,'cavalier':10,'broches':10,'tetes_vis':10}.get(n,-8 if n[:4]=='pied' else 0)-8)
    add(gab.rotate((0,0,0),(1,0,0),180),(.55,.55,.6),122,14)
    w=vtk.vtkRenderWindow();w.SetOffScreenRendering(1);w.SetSize(1700,900);w.SetMultiSamples(8);w.AddRenderer(ren)
    cam=ren.GetActiveCamera();cam.SetPosition(30,-160,110);cam.SetFocalPoint(30,0,18);cam.SetViewUp(0,0,1);cam.ParallelProjectionOn();ren.ResetCamera();cam.Zoom(1.9);w.Render()
    g=vtk.vtkWindowToImageFilter();g.SetInput(w);p=vtk.vtkPNGWriter();p.SetFileName(f'{OUT}/preview.png');p.SetInputConnection(g.GetOutputPort());p.Write()

print('jeu mini (mm) :')
for n in('touche_droite','touche_gauche'):
    e=P[n].translate((0,0,-.5)).val()
    print(' ',n,'enfoncee / cavalier %.2f'%e.distance(cav.val()),'/ barrettes %.2f'%e.distance(comp.cut(sw(10.5)).cut(sw(-10.5)).val()))
print('  couvercle / cavalier %.2f'%cv.val().distance(cav.val()),' corps / JST+fils %.2f'%c.val().distance(pins.val()))
print('  fiche JST -> carte Lunii %.2f'%(Z_PB-8+H_PIED))
