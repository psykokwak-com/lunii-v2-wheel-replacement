# Illustrations du manuel (f1.png a f8.png), a partir des pieces 3D. Windows (police Segoe UI).
# Usage : python illustrations.py      SEL=28 dans l'environnement : seulement f2 et f8
import sys,math,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
src=open('../../3d_printing/parts.py',encoding='utf8').read().split('\nbad=0\n')[0]
sys.argv=['x','.']
exec(src)
import vtk
from PIL import Image,ImageDraw,ImageFont
BL=(.93,.93,.91);RO=(.82,.09,.09);VE=(.05,.36,.18);NO=(.13,.13,.14);GR=(.62,.64,.67);CR=(.95,.85,.5);TU=(.15,.66,.63);GA=(.93,.93,.91);JS=(.97,.97,.95)
cavR=box(-1.35,3.9,6.35,9.05,Z_PCB+2.5,Z_PCB+H_CAV)
barr=box(-3.85,3.85,6.4,9.0,Z_PCB,Z_PCB+2.5).union(box(-3.85,3.85,-12.1,-6.9,Z_PCB,Z_PCB+2.5))
bro=None
for x in(-2.54,0,2.54):
    for y in(7.7,-8.2,-10.8):
        q=box(x-.32,x+.32,y-.32,y+.32,Z_PCB,Z_PCB+8.5); bro=q if bro is None else bro.union(q)
jst=box(-7,7,9.1,13.6,Z_PB-8,Z_PB)
vis=lambda p,z:cyl(1.9,z,z+1.4,p).union(cyl(.95,z-6,z,p)).cut(box(p[0]-1.1,p[0]+1.1,p[1]-.2,p[1]+.2,z+.8,z+2)).cut(box(p[0]-.2,p[0]+.2,p[1]-1.1,p[1]+1.1,z+.8,z+2))
vp=[vis(p,Z_PCB) for p in VIS]; vc=[vis(p,Z_COUV-1.1) for p in PIL]
puce=box(-2,2,-4.1,4.7,Z_PCB,Z_PCB+1.75)
bts=box(-13.5,-7.5,-3,3,Z_PCB,Z_PCB+3.6).union(box(7.5,13.5,-3,3,Z_PCB,Z_PCB+3.6)); pous=cyl(1.75,Z_PCB+3.6,Z_PCB+9.5,(10.5,0)).union(cyl(1.75,Z_PCB+3.6,Z_PCB+9.5,(-10.5,0)))
def carte(dz=0,cav=True):
    r=[(pcb,VE,dz),(puce,NO,dz),(bts,GR,dz),(pous,NO,dz),(barr,NO,dz),(bro,CR,dz),(jst,JS,dz)]
    return r+([(cavR,(1,.78,.1),dz)] if cav else [])
WC=[(.1,.1,.1),(.85,.1,.1),(.98,.98,.98),(.97,.8,.05),(.97,.5,.08),(.05,.5,.25)]  # broche 1 a droite (JP1 en haut)
def fils(dz,fin):
    o=[]
    for i,cl in enumerate(WC):
        x=5-2*i; pts=[(x,11.4,Z_PB-8+dz),(x,11.2,Z_PB-12+dz)]+[(a[0]+x*.55,a[1],a[2]) for a in fin]; o.append((pts,cl))
    return o
def rend(nom,objs,pos,foc,up,zoom,tubes=(),taille=(1500,1000),lab=(),fond=(.945,.955,.965)):
    ren=vtk.vtkRenderer();ren.SetBackground(*fond)
    def act(pd_conn,cl):
        m=vtk.vtkPolyDataMapper();m.SetInputConnection(pd_conn);m.ScalarVisibilityOff();a=vtk.vtkActor();a.SetMapper(m);p=a.GetProperty();p.SetColor(*cl);p.SetAmbient(.28);p.SetDiffuse(.72);p.SetSpecular(.08);ren.AddActor(a);return a
    for q,cl,dz in objs:
        q=cq.Compound.makeCompound([v for v in q.vals()]);vs,ts=q.tessellate(.04,.12)
        pd=vtk.vtkPolyData();pt=vtk.vtkPoints();ca=vtk.vtkCellArray()
        for v in vs:pt.InsertNextPoint(v.x,v.y,v.z+dz)
        for t in ts:
            ca.InsertNextCell(3)
            for i in t:ca.InsertCellPoint(i)
        pd.SetPoints(pt);pd.SetPolys(ca)
        cln=vtk.vtkCleanPolyData();cln.SetInputData(pd)
        n=vtk.vtkPolyDataNormals();n.SetInputConnection(cln.GetOutputPort());n.SplittingOn();n.SetFeatureAngle(30);act(n.GetOutputPort(),cl)
        f=vtk.vtkFeatureEdges();f.SetInputConnection(cln.GetOutputPort());f.SetFeatureAngle(32);f.BoundaryEdgesOff();f.NonManifoldEdgesOff();f.ManifoldEdgesOff();f.FeatureEdgesOn();f.ColoringOff()
        a=act(f.GetOutputPort(),(.18,.2,.24));a.GetProperty().SetLineWidth(2.2);a.GetProperty().LightingOff()
    for pts,cl in tubes:
        sp=vtk.vtkParametricSpline();P0=vtk.vtkPoints();[P0.InsertNextPoint(*p) for p in pts];sp.SetPoints(P0)
        fs=vtk.vtkParametricFunctionSource();fs.SetParametricFunction(sp);fs.SetUResolution(80);t=vtk.vtkTubeFilter();t.SetInputConnection(fs.GetOutputPort());t.SetRadius(.65);t.SetNumberOfSides(16);act(t.GetOutputPort(),cl)
    w=vtk.vtkRenderWindow();w.SetOffScreenRendering(1);w.SetSize(*taille);w.SetMultiSamples(8);w.AddRenderer(ren)
    cam=ren.GetActiveCamera();cam.SetPosition(*pos);cam.SetFocalPoint(*foc);cam.SetViewUp(*up);cam.ParallelProjectionOn();cam.SetParallelScale(zoom);ren.ResetCameraClippingRange()
    lk=vtk.vtkLightKit();lk.AddLightsToRenderer(ren);lk.SetKeyLightIntensity(.85);w.Render()
    g=vtk.vtkWindowToImageFilter();g.SetInput(w);p=vtk.vtkPNGWriter();p.SetFileName(nom);p.SetInputConnection(g.GetOutputPort());p.Write()
    im=Image.open(nom).convert('RGB');d=ImageDraw.Draw(im);F=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',34)
    def pr(p3):
        ren.SetWorldPoint(*p3,1);ren.WorldToDisplay();a=ren.GetDisplayPoint();return a[0],taille[1]-a[1]
    for l in lab:
        t,p3,(tx,ty)=l[:3];x,y=pr(p3);co=(20,40,70)
        b=d.multiline_textbbox((0,0),t,font=F,spacing=4);W,H=b[2],b[3]
        x0=tx if x>tx+W/2 else tx; ax=tx+W+12 if x>tx+W else (tx-12 if x<tx else tx+W/2); ay=ty+H/2+3 if (x>tx+W or x<tx) else (ty+H+10 if y>ty else ty-2)
        d.line([(ax,ay),(x,y)],fill='white',width=9);d.line([(ax,ay),(x,y)],fill=co,width=4);d.ellipse([x-9,y-9,x+9,y+9],fill=co,outline='white',width=3)
        d.rounded_rectangle([tx-12,ty-4,tx+W+12,ty+H+12],10,fill='white',outline=co,width=2);d.multiline_text((tx,ty),t,font=F,fill=co,spacing=4)
    im.save(nom);print(nom,flush=True)
def fleche(nom,p,txt,sens):  # fleche "ecran"
    im=Image.open(nom);d=ImageDraw.Draw(im);F=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',36);x,y=p;s={'h':(0,-1),'b':(0,1)}[sens];c=(190,80,0)
    d.line([(x,y),(x,y+s[1]*70)],fill=c,width=12);d.polygon([(x-24,y+s[1]*64),(x+24,y+s[1]*64),(x,y+s[1]*108)],fill=c)
    d.text((x,y-s[1]*30),txt,font=F,fill=c,anchor='mm');im.save(nom)
pieds=lambda dz=0:[(pied.translate((p[0],p[1],0)),BL,dz) for p in PIEDS]
def tube(moitie=None,plaque=True):
    t=cyl(23.3,E_COLL,28).cut(cone(E_COLL,29,JEU+.25))
    if plaque: t=t.union(box(-36,36,-30,30,26,28).cut(cyl(22,25,29))).cut(cone(E_COLL,29,JEU+.25))
    for s in(1,-1): t=t.cut(box(min(s*20,s*26),max(s*20,s*26),-L_ENC/2,L_ENC/2,0,E_COLL+H_ENC))
    return t.cut(moitie) if moitie is not None else t
which=set(sys.argv0) if 0 else None
sel=os.environ.get('SEL','12345678')
if '1' in sel:
    rend('f1.png',[(c,BL,0)]+pieds(-16)+carte(26)+[(vp[0],GR,44),(vp[1],GR,44),(kd,RO,42),(kg,RO,42),(cv,BL,56),(vc[0],GR,68),(vc[1],GR,68)],(-55,-190,95),(0,0,40),(0,0,1),68,taille=(1200,1500),
     lab=[('2 vis M2×6',(0,-17,Z_COUV+68),(60,60)),('Couvercle',(-19,-7,Z_COUV+56),(40,240)),('Touche gauche',(-12,-6,H_TOTAL+42),(30,395)),('Touche droite',(12,-6,H_TOTAL+42),(925,395)),('2 vis M2×6',(13,-10.2,Z_PCB+45),(960,560)),('Carte',(-16,-7,Z_PCB+26),(60,640)),('Corps',(-18,-10,14),(50,960)),('Ergot',(22.3,-1,3),(1040,1000)),('4 pieds',(-12.6,-14,-17),(60,1330))])
if '2' in sel:
    g2=gab.translate((0,0,E_COLL-2.5)); cut=box(-60,60,-60,0,-20,60)
    lime=box(8,75,-1.4,1.4,1.6,3.4)
    # vue interieur : facade posee face sur la table -> z vers le bas
    rend('f2.png',[(tube(),TU,0),(g2,GA,-16),(lime,GR,-16)],(60,-120,-130),(4,0,4),(0,0,-1),45,
     lab=[('Gabarit, flèche vers\nle haut de la Lunii',(-14,14,-16.5),(1130,60)),('Lime (3,4 mm maxi)',(45,-1,-14.5),(40,330)),('Encoche à obtenir',(23.0,-1.6,3),(40,600)),('Tube de la molette',(-14,-18.5,8),(1130,560)),('Façade, posée face\ncontre la table',(-31,-24,26),(1100,860))])
if '3' in sel:
    rend('f3.png',[(c,BL,0)]+pieds(-9),(35,-80,-150),(0,0,4),(0,1,0),31,lab=[('4 pieds identiques,\npartie large dehors',(-12.6,-12.6,-10),(1060,800)),('Dessous du corps',(19,-9,0),(40,840)),('Ergot',(22.4,0,3),(60,430)),('Ergot',(-22.4,0,2),(1300,430))])
if '4' in sel:
    f=fils(20,[(0,8,8),(0,4,-6),(0,2,-16),(0,0,-26)])
    rend('f4.png',[(c.cut(box(-60,60,-60,-2.9,-60,60)).cut(box(-60,60,-60,0,-60,60)),BL,0)]+pieds()[1:3]+carte(20),(-50,-170,60),(0,0,16),(0,0,1),37,tubes=f,
     lab=[('Carte, poussoirs vers le haut',(-14,-9,Z_PCB+20),(40,240)),('Fiche JST',(-6,9.2,Z_PB+15),(120,450)),('Rebord\nd\'appui',(-17.8,5,Z_PB-1.2),(60,620)),('Câble passé par\nle dessous du corps',(1,2,-14),(1040,820))])
if '5' in sel:
    rend('f5.png',[(c,BL,0)]+pieds()+carte()+[(vp[0],GR,0),(vp[1],GR,0)],(0,-22,200),(0,0,10),(0,1,0),27,
     lab=[('Cavalier sur RUN\n(côté droit)',(2,7.7,Z_PCB+9.5),(1090,150)),('Vis M2×6',(-13,-10.2,Z_PCB+1.4),(70,800)),('Vis M2×6',(13,-10.2,Z_PCB+1.4),(1210,800)),('Encoche de la carte\nautour du plot',(-1,16.5,Z_CB),(60,120)),('Broches de\nprogrammation',(0,-9.5,Z_PCB+8),(1150,560))]); fleche('f5.png',(750,1000-895+20),'','h') if 0 else None
if '6' in sel:
    rend('f6.png',[(c,BL,0)]+carte()+[(vp[0],GR,0),(vp[1],GR,0),(kd,RO,17),(kg,RO,17)],(-45,-95,150),(0,0,20),(0,1,0),31,
     lab=[('Touche gauche',(-11,-9,H_TOTAL+17),(60,760)),('Touche droite',(12,-9,H_TOTAL+17),(1190,760)),('Poussoir',(10.5,-1.5,Z_PCB+6),(1230,560))])
    ret=lambda q:q.rotate((0,0,0),(0,1,0),180)
    rend('f6b.png',[(ret(kd),RO,0),(ret(kg),RO,0)],(0,-60,160),(0,0,-28),(0,1,0),23,taille=(1500,860),
     lab=[('Touches identiques, vues de dessous',(-12,4,-27.3),(60,40)),('Appui du poussoir',(10.5,0,-27.3),(1110,700))])
if '7' in sel:
    rend('f7.png',[(c,BL,0)]+[(kd,RO,0),(kg,RO,0),(cv,BL,12),(vc[0],GR,24),(vc[1],GR,24)]+pieds(),(-50,-150,110),(0,0,27),(0,0,1),39,
     lab=[('2 vis M2×6',(0,-17,Z_COUV+24),(80,120)),('Couvercle',(-19,-7,Z_COUV+12),(60,400)),('Corps',(17,-12,12),(1250,760))])
if '8' in sel:
    rend('f8.png',[(tube(),TU,0),(c,BL,0)]+carte()+pieds(),(50,-85,-150),(0,2,10),(0,1,0),38,tubes=fils(0,[(0,14,-3),(0,24,-7),(0,48,-9)]),
     lab=[('Ergot dans\nl\'encoche',(22.6,0,3),(40,330)),('Ergot dans\nl\'encoche',(-22.6,0,2.5),(1240,330)),('Façade vue\nde l\'intérieur',(30,-24,26),(40,800)),('Collerette contre le tube',(-10,-19.6,0),(1030,860)),('Haut de\nla Lunii',(-34,24,26),(1230,60))])
