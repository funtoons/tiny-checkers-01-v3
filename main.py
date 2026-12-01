# Tiny checkers v3 (MIT): fork of checkers-lite by ljiang9, github.com/ljiang9/checkers-lite.
# Alpha-beta + capture quiescence, transposition table, killer/history, iterative deepening, fixed nodes.
import json,os,sys
from urllib.request import Request,urlopen
from urllib.error import HTTPError
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
ADV=[0,0,2,4,7,11,16,0];BUD=20000;MAXD=12;MATE=100000;INF=10**9
A=[-1]*128;P=[[0]*32 for _ in range(5)]
for i in range(32):
 r,k=divmod(i,4);f=2*k+(r&1)
 for d,(x,y) in enumerate(((1,-1),(1,1),(-1,-1),(-1,1))):
  u,v=r+x,f+y
  if 0<=u<8 and 0<=v<8:A[i*4+d]=u*4+(v-(u&1))//2
 P[1][i]=100+ADV[r]+3*(1<r<6)*(1<f<6)-(f%7==0)+(r==0)*(8*(f in(2,6))+4*(f==4))
 P[2][i]=124+3*(min(f,7-f)+min(r,7-r));P[4][i]=-P[2][i]
P[3]=[-x for x in P[1][::-1]]
R=(0,(0,1),(0,1,2,3),(2,3),(0,1,2,3))
T={};KL={};HI={};ND=[0]
class Ab(Exception):pass
def C(b,s,p,pa,tk,out):
 a=False
 for x in R[p]:
  m=A[s*4+x];l=A[m*4+x] if m>=0 else -1
  if m<0 or l<0 or b[l]:continue
  v=b[m]
  if not v or (v<3)==(p<3) or tk>>m&1:continue
  a=True;b[m]=0;b[s]=0;b[l]=p
  if p in(1,3) and l//4==(7 if p<3 else 0):out.append(pa+[l])
  else:C(b,l,p,pa+[l],tk|1<<m,out)
  b[m]=v;b[s]=p;b[l]=0
 if not a and len(pa)>1:out.append(pa)
def G(b,s,q=0):
 o=[]
 for i in range(32):
  p=b[i]
  if p and (p<3)==(s==0):C(b,i,p,[i],0,o)
 if o or q:return o
 for i in range(32):
  p=b[i]
  if p and (p<3)==(s==0):
   for x in R[p]:
    t=A[i*4+x]
    if t>=0 and not b[t]:o.append([i,t])
 return o
def D(b,pa):
 p=b[pa[0]];c=[];u=pa[0];b[u]=0
 for t in pa[1:]:
  dr=1 if t//4>u//4 else -1;fu=2*(u%4)+(u//4&1);ft=2*(t%4)+(t//4&1);df=1 if ft>fu else -1
  m=A[u*4+(dr<0)*2+(df>0)]
  if b[m]:c.append((m,b[m]));b[m]=0
  u=t
 w=False
 if p in(1,3) and pa[-1]//4==(7 if p==1 else 0):p+=1;w=True
 b[pa[-1]]=p
 return (pa[0],p,c,w)
def E(b,pa,i):
 s,p,c,w=i;b[pa[-1]]=0
 for m,v in c:b[m]=v
 b[s]=p-1 if w else p
def V(b):
 s=0
 for i,p in enumerate(b):
  if p:s+=P[p][i]
 return s
def O(mv,s,pl,tm):
 def k(m):
  c=m[0]*32+m[1]
  if c==tm:return 1<<30
  q=0
  if len(m)>2 or abs(m[1]//4-m[0]//4)==2:
   q+=1000*(len(m)-1)
   if m[-1]//4 in(0,7):q+=500
  if c in KL.get(pl,()):q+=9000
  return q+HI.get((s,m[0],m[1]),0)
 mv.sort(key=k,reverse=True)
def S(b,s,d,a,be,pl):
 ND[0]+=1
 if ND[0]>=BUD:raise Ab
 tm=-1
 if d>0:
  k=(bytes(b),s);e=T.get(k)
  if e:
   tm=e[3]
   if e[0]==d:
    _,v,g,_=e
    if v>MATE-1000:v-=pl
    elif v<-MATE+1000:v+=pl
    if g==0:return v
    if g==1 and v>=be:return v
    if g==2 and v<=a:return v
 mv=G(b,s,1 if d<=0 else 0)
 if not mv:
  if d<=0 and G(b,s,0):return V(b)*(1 if s==0 else -1)
  return -MATE+pl
 O(mv,s,pl,tm);w=-INF;bm=mv[0];oa=a
 for m in mv:
  i=D(b,m);v=-S(b,s^1,d-1,-be,-a,pl+1);E(b,m,i)
  if v>w:w=v;bm=m
  if w>a:a=w
  if a>=be:
   if d>0:
    q=m[0]*32+m[1];l=KL.setdefault(pl,[])
    if q not in l:l.insert(0,q);del l[2:]
    HI[(s,m[0],m[1])]=HI.get((s,m[0],m[1]),0)+d*d
   break
 if d<=0:return w
 g=2 if w<=oa else (1 if w>=be else 0)
 sv=w+pl if w>MATE-1000 else (w-pl if w<-MATE+1000 else w)
 T[k]=(d,sv,g,bm[0]*32+bm[1])
 return w
def H(b,s,legal):
 if len(legal)==1:return legal[0]
 ND[0]=0;sv=b[:];be=legal[0];mv=legal
 for d in range(1,MAXD+1):
  try:
   sc=[];al=-INF
   for m in mv:
    i=D(b,m);v=-S(b,s^1,d-1,-INF,-al,1);E(b,m,i);sc.append((v,m))
    if v>al:al=v
   sc.sort(reverse=True);mv=[m for _,m in sc];be=mv[0]
  except Ab:
   b[:]=sv;break
 return be
def post(p,bo):
 q=Request(U+p,data=json.dumps(bo).encode(),headers={"content-type":"application/json"})
 try:
  with urlopen(q) as r:return json.load(r)
 except HTTPError as e:sys.exit(f"{p}: HTTP {e.code} {e.read().decode(errors='replace')}")
def pm(m):
 return [(r:=int(m[i+1])-1)*4+(ord(m[i])-97-(r&1))//2 for i in range(0,len(m),2)]
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 T.clear();KL.clear();HI.clear()
 while g["status"]=="your_move":
  ps=g["position"].split();s=ps[1]>"b";b=["bBwW".find(ch)+1 for ch in ps[0]]
  lm={tuple(pm(m)):m for m in g["legal_moves"]}
  g=post("/move",{"game":g["game"],"move":lm[tuple(H(b,s,list(lm)))]})
