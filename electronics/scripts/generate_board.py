import pcbnew as P, heapq, sys, math
OUT=sys.argv[1]; FP=sys.argv[2]
mm=P.FromMM; V=lambda x,y:P.VECTOR2I(mm(x),mm(y))
W,H=38.0,38.0; CX,CY,RB=19.0,19.0,18.5; NW,NYY=3.3,13.8; OX,OY=100.0,100.0
b=P.BOARD(); 
ds=b.GetDesignSettings(); ds.m_TrackMinWidth=mm(.2); ds.m_MinClearance=mm(.2); ds.m_CopperEdgeClearance=mm(.3); ds.m_MinResolvedSpokes=1
nets={}
def net(n):
    if n not in nets: nets[n]=P.NETINFO_ITEM(b,n); b.Add(nets[n])
    return nets[n]
R='Resistor_SMD/R_0805_2012Metric_Pad1.20x1.40mm_HandSolder'; C='Capacitor_SMD/C_0805_2012Metric_Pad1.18x1.45mm_HandSolder'
PH='Connector_PinHeader_2.54mm/PinHeader_'
T='Button_Switch_THT/SW_PUSH_6mm_H9.5mm'
def U(ref,val,fp,x,y,rot,pn,rp): return (ref,val,fp,CX+x,CY-y,rot,pn,None if rp is None else (rp[0],-rp[1]))
comps=[
U('U1','ATtiny84A-SSU','Package_SO/SOIC-14_3.9x8.7mm_P1.27mm',0,.3,0,{1:'VCC',2:'BP_SUIV',3:'BP_PREC',4:'RST',7:'MOSI',8:'MISO',9:'SCK',10:'PA3',11:'PA2',12:'PA1',13:'PA0',14:'GND'},(0,0)),
U('SW1','PRECEDENT',T,-10.5-3.25,2.25,0,{1:'BP_PREC',2:'GND'},None),
U('SW2','SUIVANT',T,10.5-3.25,2.25,0,{1:'BP_SUIV',2:'GND'},None),
U('JP1','RUN/PROG',PH+'1x03_P2.54mm_Vertical',2.54,7.7,270,{1:'RUN_3V3',2:'VCC',3:'ISP_5V'},None),
U('J1','JST PH 6','Connector_JST/JST_PH_B6B-PH-K_1x06_P2.00mm_Vertical',5.0,11.9,0,{1:'LUNII_3V3',2:'GND',3:'LIGNE_1',4:'LIGNE_2',5:'LIGNE_4',6:'LIGNE_8'},None),
U('J3','ISP',PH+'2x03_P2.54mm_Vertical',-2.54,-10.8,90,{1:'ISP_MISO',2:'ISP_5V',3:'ISP_SCK',4:'ISP_MOSI',5:'ISP_RST',6:'GND'},None),
U('R1','100',R,10.2,9.6,180,{1:'LUNII_3V3',2:'RUN_3V3'},(0,1.4)),
U('C1','100n',C,-7.6,5.6,0,{1:'GND',2:'VCC'},(0,1.4)),
U('R2','10k',R,-12.6,5.6,0,{1:'VCC',2:'RST'},(0,1.4)),
U('R3','330',R,8.2,5.6,0,{1:'PA0',2:'LIGNE_1'},(0,1.4)),
U('R4','330',R,13.3,5.6,0,{1:'PA1',2:'LIGNE_2'},(0,1.4)),
U('R5','330',R,8.2,-5.4,0,{1:'PA2',2:'LIGNE_4'},(0,-1.4)),
U('R6','330',R,13.3,-5.4,0,{1:'PA3',2:'LIGNE_8'},(0,-1.4)),
U('R7','1k',R,-12.9,-5.4,0,{1:'ISP_RST',2:'RST'},(0,-1.4)),
U('R8','1k',R,-7.8,-5.4,0,{1:'ISP_MOSI',2:'MOSI'},(0,1.3)),
U('R9','1k',R,8.0,-8.2,0,{1:'ISP_SCK',2:'SCK'},(0,-1.4)),
U('R10','1k',R,-8.0,-8.2,0,{1:'ISP_MISO',2:'MISO'},(0,-1.4))]
HOLES=[(-13,-10.2),(13,-10.2)]
def inside(X,Y,m):
    x,y=X-CX,CY-Y
    if x*x+y*y>(RB-m)**2: return False
    if abs(x)<NW+m and abs(y)>NYY-m: return False
    return all(math.hypot(x-a,y-c)>1.1+m+.9*(m<1.5) for a,c in HOLES)
pads=[]
for ref,val,fp,x,y,rot,pn,rp in comps:
    lib,name=fp.split('/'); f=P.FootprintLoad(FP+'/'+lib+'.pretty',name); assert f,fp
    f.SetReference(ref); f.SetValue(val); f.SetPosition(V(OX+x,OY+y)); f.SetOrientationDegrees(rot); b.Add(f)
    if ref=='J1': f.Flip(f.GetPosition(),P.FLIP_DIRECTION_LEFT_RIGHT)   # connecteur sous la carte
    f.SetFPID(P.LIB_ID(lib,name))
    f.Value().SetVisible(False); r=f.Reference(); r.SetTextSize(V(.7,.7)); r.SetTextThickness(mm(.1))
    if rp is None: r.SetVisible(False)
    else: r.SetPosition(V(OX+x+rp[0],OY+y+rp[1])); r.SetTextAngleDegrees(90 if ref=='U1' else 0)
    for p in f.Pads():
        n=pn.get(int(p.GetNumber()))
        if n: p.SetNet(net(n))
        if ref=='SW2' and n=='GND': p.SetLocalZoneConnection(P.ZONE_CONNECTION_FULL)
        bb=p.GetBoundingBox(); t=p.GetAttribute()==P.PAD_ATTRIB_PTH
        pads.append((n,P.ToMM(bb.GetLeft())-OX,P.ToMM(bb.GetTop())-OY,P.ToMM(bb.GetRight())-OX,P.ToMM(bb.GetBottom())-OY,t,P.ToMM(p.GetPosition().x)-OX,P.ToMM(p.GetPosition().y)-OY))
# contour : disque avec 2 encoches
yo=math.sqrt(RB*RB-NW*NW)
def edge(sh): sh.SetLayer(P.Edge_Cuts);sh.SetWidth(mm(.1));b.Add(sh)
def ln(a,c): q=P.PCB_SHAPE(b,P.SHAPE_T_SEGMENT);q.SetStart(V(OX+CX+a[0],OY+CY-a[1]));q.SetEnd(V(OX+CX+c[0],OY+CY-c[1]));edge(q)
def arc(a,m,c):
    q=P.PCB_SHAPE(b,P.SHAPE_T_ARC);q.SetArcGeometry(*[V(OX+CX+k[0],OY+CY-k[1]) for k in(a,m,c)]);edge(q)
arc((NW,yo),(RB,0),(NW,-yo));arc((-NW,-yo),(-RB,0),(-NW,yo))
for sg in(1,-1): ln((NW,sg*yo),(NW,sg*NYY));ln((NW,sg*NYY),(-NW,sg*NYY));ln((-NW,sg*NYY),(-NW,sg*yo))
for k,(a,c) in enumerate(HOLES):
    f=P.FootprintLoad(FP+'/MountingHole.pretty','MountingHole_2.2mm_M2');f.SetFPID(P.LIB_ID('MountingHole','MountingHole_2.2mm_M2'));f.SetReference('H%d'%(k+1));f.SetPosition(V(OX+CX+a,OY+CY-c));f.Reference().SetVisible(False);f.Value().SetVisible(False);b.Add(f)
# --- routeur en grille, 2 couches ---
G=.1; NX,NY=int(W/G)+1,int(H/G)+1; CL=.21; VR=.3
def width(n): return .4 if n in('VCC','RUN_3V3','LUNII_3V3','ISP_5V') else .25
segs=[];vias=[]   # (net,x1,y1,x2,y2,layer,w) / (net,x,y)
def blocked(n,half):
    B=[bytearray(NX*NY),bytearray(NX*NY)]
    def rect(l,x1,y1,x2,y2,m,rnd=True):
        for j in range(max(0,math.floor((y1-m)/G)),min(NY-1,math.ceil((y2+m)/G))+1):
            for i in range(max(0,math.floor((x1-m)/G)),min(NX-1,math.ceil((x2+m)/G))+1):
                X,Y=i*G,j*G; dx=max(x1-X,0,X-x2); dy=max(y1-Y,0,Y-y2)
                if dx*dx+dy*dy<(m-1e-6)**2: B[l][j*NX+i]=1
    m=half+CL
    for pn,x1,y1,x2,y2,t,_,_ in pads:
        if pn!=n or pn is None:
            for l in((0,1) if t else (0,)): rect(l,x1,y1,x2,y2,m)
    for sn,x1,y1,x2,y2,l,w in segs:
        if sn!=n:
            k=max(1,int(max(abs(x2-x1),abs(y2-y1))/G)); r=m+w/2
            for q in range(0,k+1): X=x1+(x2-x1)*q/k;Y=y1+(y2-y1)*q/k; rect(l,X,Y,X,Y,r)
    for vn,x,y in vias:
        if vn!=n:
            for l in(0,1): rect(l,x,y,x,y,m+VR)
    e=int((half+.35)/G)+1
    for l in(0,1):
        for j in range(NY):
            for i in range(NX):
                if not inside(i*G,j*G,half+.52): B[l][j*NX+i]=1
    return B
def route(n):
    w=width(n); B=blocked(n,w/2); BV=blocked(n,VR)
    for p in pads:            # jamais de via dans une pastille CMS
        if not p[5]:
            for j in range(max(0,int((p[2]-.4)/G)),min(NY-1,int((p[4]+.4)/G)+1)+1):
                for i in range(max(0,int((p[1]-.4)/G)),min(NX-1,int((p[3]+.4)/G)+1)+1): BV[0][j*NX+i]=1
    ps=[p for p in pads if p[0]==n]
    def cells(p): i,j=round(p[6]/G),round(p[7]/G); return [(l,i,j) for l in((0,1) if p[5] else (0,))]
    tree=set(cells(ps[0])); rest=ps[1:]
    while rest:
        goal={c:p for p in rest for c in cells(p)}
        D={c:0 for c in tree};prev={};h=[(0,c) for c in tree];heapq.heapify(h);end=None;done=set()
        while h:
            d,c=heapq.heappop(h)
            if c in done: continue
            done.add(c)
            if c in goal: end=c;break
            l,i,j=c
            for dx,dy,k in((1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.42),(1,-1,1.42),(-1,1,1.42),(-1,-1,1.42)):
                a,o=i+dx,j+dy
                if 0<=a<NX and 0<=o<NY and not B[l][o*NX+a]:
                    pc=prev.get(c); t=0
                    if pc and pc[0]==l and (i-pc[1],j-pc[2])!=(dx,dy): t=.6
                    nd=d+k*(1.15 if l else 1)+t
                    if nd<D.get((l,a,o),1e9): D[(l,a,o)]=nd;prev[(l,a,o)]=c;heapq.heappush(h,(nd,(l,a,o)))
            if not BV[0][j*NX+i] and not BV[1][j*NX+i]:
                q=(1-l,i,j); nd=d+25
                if nd<D.get(q,1e9): D[q]=nd;prev[q]=c;heapq.heappush(h,(nd,q))
        if end is None: return False
        path=[end]
        while path[-1] in prev: path.append(prev[path[-1]])
        rest.remove(goal[end]); tree|=set(path)
        a=0
        while a<len(path)-1:
            c0,c1=path[a],path[a+1]
            if c0[0]!=c1[0]:
                pt=(c0[1]*G,c0[2]*G)
                if not any(p[5] and p[0]==n and math.hypot(p[6]-pt[0],p[7]-pt[1])<.2 for p in pads): vias.append((n,*pt))
                a+=1;continue
            d=(c1[1]-c0[1],c1[2]-c0[2]);k=a+1
            while k<len(path)-1 and path[k+1][0]==c0[0] and (path[k+1][1]-path[k][1],path[k+1][2]-path[k][2])==d:k+=1
            e=path[k]; segs.append((n,c0[1]*G,c0[2]*G,e[1]*G,e[2]*G,c0[0],w)); a=k
    return True
order=['PA0','PA1','PA2','PA3','LIGNE_1','LIGNE_2','LIGNE_4','LIGNE_8','LUNII_3V3','RUN_3V3','ISP_SCK','ISP_MOSI','ISP_MISO','ISP_RST','RST','MOSI','BP_SUIV','BP_PREC','VCC','MISO','SCK','ISP_5V','GND']
assert set(order)==set(nets)
for tries in range(14):
    segs.clear();vias.clear();bad=None
    for n in order:
        if not route(n): bad=n;break
    if not bad: break
    order.remove(bad);order.insert(0,bad)
print('routage', 'OK' if not bad else 'ECHEC '+bad,'essais',tries+1,'vias',len(vias))
for n,x1,y1,x2,y2,l,w in segs:
    t=P.PCB_TRACK(b);t.SetStart(V(OX+x1,OY+y1));t.SetEnd(V(OX+x2,OY+y2));t.SetLayer(P.B_Cu if l else P.F_Cu);t.SetWidth(mm(w));t.SetNet(nets[n]);b.Add(t)
def via(n,x,y):
    v=P.PCB_VIA(b);v.SetPosition(V(OX+x,OY+y));v.SetWidth(mm(2*VR));v.SetDrill(mm(.3));v.SetNet(nets[n]);b.Add(v)
for v in vias: via(*v)
# vias de masse là où c'est libre
BV=blocked('GND',VR); gp=[]
for x,y in[(CX+a,CY-c) for a,c in((0,2),(0,-2),(-16.5,0),(16.5,0),(5.5,-7),(-5,9.5),(-11,9.5),(6,-13.5),(-6,-13.5),(14.5,8.5),(-5.2,2.8),(5.2,-1),(16,-3),(-16,-3))]:
    best=None
    for i in range(-15,16):
        for j in range(-15,16):
            a,o=round(x/G)+i,round(y/G)+j
            if 0<=a<NX and 0<=o<NY and not BV[0][o*NX+a] and not BV[1][o*NX+a] and not any(p[1]-.4<a*G<p[3]+.4 and p[2]-.4<o*G<p[4]+.4 for p in pads):
                d=i*i+j*j
                if best is None or d<best[0]: best=(d,a*G,o*G)
    if best and all(math.hypot(best[1]-q[0],best[2]-q[1])>1 for q in gp): gp.append(best[1:]);via('GND',*best[1:])
for l in(P.F_Cu,P.B_Cu):
    z=P.ZONE(b);z.SetLayer(l);z.SetNet(nets['GND']);o=z.Outline();o.NewOutline()
    pts=[]
    rr=RB-.6;n0=NW+.6;a0=math.asin(n0/rr)
    for sg in(1,-1):
        pts+=[(CX+sg*n0,CY-sg*(NYY-.6))]+[(CX+sg*rr*math.sin(a0+(math.pi-2*a0)*k/60),CY-sg*rr*math.cos(a0+(math.pi-2*a0)*k/60)) for k in range(61)]+[(CX+sg*n0,CY+sg*(NYY-.6))]
    for x,y in pts:o.Append(mm(OX+x),mm(OY+y))
    z.SetLocalClearance(mm(.25));z.SetMinThickness(mm(.25));z.SetThermalReliefGap(mm(.3));z.SetThermalReliefSpokeWidth(mm(.4));z.SetIslandRemovalMode(P.ISLAND_REMOVAL_MODE_ALWAYS);b.Add(z)
def txt(x,y,m,sz=.8,layer=P.F_SilkS,just=0,rot=0):
    t=P.PCB_TEXT(b);t.SetText(m);t.SetPosition(V(OX+x,OY+y));t.SetTextSize(V(sz,sz));t.SetTextThickness(mm(sz*.16));t.SetLayer(layer);t.SetTextAngleDegrees(rot)
    t.SetHorizJustify({0:P.GR_TEXT_H_ALIGN_CENTER,1:P.GR_TEXT_H_ALIGN_LEFT,-1:P.GR_TEXT_H_ALIGN_RIGHT}[just])
    if layer==P.B_SilkS:t.SetMirrored(True)
    b.Add(t)
def ut(x,y,m,sz=.8,layer=P.F_SilkS,just=0,rot=0): txt(CX+x,CY-y,m,sz,layer,just,rot)
ut(4.3,7.0,'RUN',.8,just=1);ut(-4.3,7.7,'PROG',.8,just=-1)
ut(-10.5,0,'<',1.6);ut(10.5,0,'>',1.6);ut(5.3,-11.6,'ISP',.8,just=1)
B=P.B_SilkS
for i,m in enumerate(('3V','G','1','2','4','8')): ut(5-2*i,10.15,m,.8)
ut(0,-5.9,'J1: 1=3V3 2=GND 3=L1 4=L2 5=L4 6=L8',.8,B)
ut(0,5.4,'LUNII 2 BOUTONS v3',1,B);ut(0,.6,'RUN = jouer',.9,B);ut(0,-1.2,'PROG = flasher',.9,B);ut(0,-4.2,'Pas de + batterie sur 3V3',.8,B)
P.ZONE_FILLER(b).Fill(b.Zones())
P.SaveBoard(OUT,b)
