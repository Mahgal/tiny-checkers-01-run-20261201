import os,json,urllib.request
U=os.environ.get("MAKEFUN_ENV_URL","http://store:8080")
SQ=[(2*k+r%2,r)for r in range(8)for k in range(4)]
IDX={s:i for i,s in enumerate(SQ)}
ST=[[IDX.get((f+df,r+dr),-1)for dr,df in((1,1),(1,-1),(-1,1),(-1,-1))]for f,r in SQ]
NAME=["abcdefgh"[f]+str(r+1)for f,r in SQ]
MP=[r*6+(6 if f in(3,4)else 0)+(5 if r==0 else 0)for f,r in SQ]
BUDGET=30000;nodes=0;TT={}
class Abort(Exception):pass
def bits(x):
 while x:
  l=x&-x;yield l.bit_length()-1;x^=l
def mk(m,k,em,ek,t):return(m,k,em,ek)if t==0 else(em,ek,m,k)
def gen(b,t):
 bm,bk,wm,wk=b
 if t==0:m,k,em,ek,dirs,crown=bm,bk,wm,wk,(0,1),7
 else:m,k,em,ek,dirs,crown=wm,wk,bm,bk,(2,3),0
 occ=bm|bk|wm|wk;caps=[]
 def dfs(pos,path,m,k,em,ek,king):
  e=em|ek;o=m|k|e;found=0
  for d in((0,1,2,3)if king else dirs):
   mid=ST[pos][d]
   if mid<0:continue
   land=ST[mid][d]
   if land<0 or not(e>>mid)&1 or(o>>land)&1:continue
   found=1;nem=em&~(1<<mid);nek=ek&~(1<<mid)
   if king:dfs(land,path+(land,),m,(k&~(1<<pos))|(1<<land),nem,nek,1)
   elif SQ[land][1]==crown:caps.append((path+(land,),mk(m&~(1<<pos),k|(1<<land),nem,nek,t),1))
   else:dfs(land,path+(land,),(m&~(1<<pos))|(1<<land),k,nem,nek,0)
  if not found and len(path)>1:caps.append((path,mk(m,k,em,ek,t),1))
 for i in bits(m):dfs(i,(i,),m,k,em,ek,0)
 for i in bits(k):dfs(i,(i,),m,k,em,ek,1)
 if caps:return caps
 moves=[]
 for i in bits(m):
  for d in dirs:
   j=ST[i][d]
   if j>=0 and not(occ>>j)&1:
    if SQ[j][1]==crown:moves.append(((i,j),mk(m&~(1<<i),k|(1<<j),em,ek,t),0))
    else:moves.append(((i,j),mk((m&~(1<<i))|(1<<j),k,em,ek,t),0))
 for i in bits(k):
  for d in(0,1,2,3):
   j=ST[i][d]
   if j>=0 and not(occ>>j)&1:moves.append(((i,j),mk(m,(k&~(1<<i))|(1<<j),em,ek,t),0))
 return moves
def qs(b,t,alpha,beta,nocap,ply):
 global nodes;nodes+=1
 if nodes>BUDGET:raise Abort
 if nocap>=40:return 0
 moves=gen(b,t)
 if not moves:return-100000+ply
 if not moves[0][2]:
  bm,bk,wm,wk=b;s=0
  for i in bits(bm):s+=100+MP[i]
  for i in bits(bk):s+=280
  for i in bits(wm):s-=100+MP[31-i]
  for i in bits(wk):s-=280
  return s if t==0 else-s
 best=-10**6
 for path,nb,iscap in moves:
  v=-qs(nb,1-t,-beta,-alpha,0,ply+1)
  if v>best:best=v
  if v>alpha:alpha=v
  if alpha>=beta:break
 return best
def search(b,t,depth,alpha,beta,nocap,ply):
 global nodes;nodes+=1
 if nodes>BUDGET:raise Abort
 if nocap>=40:return 0
 if depth<=0:return qs(b,t,alpha,beta,nocap,ply)
 key=(b,t);ent=TT.get(key);ttm=ent[3]if ent else None
 if ent and ent[0]>=depth:return ent[1]
 moves=gen(b,t)
 if not moves:return-100000+ply
 moves.sort(key=lambda m:(m[0]!=ttm,-len(m[0])))
 best=-10**6;bp=None;a0=alpha
 for path,nb,iscap in moves:
  v=-search(nb,1-t,depth-1,-beta,-alpha,0 if iscap else nocap+1,ply+1)
  if v>best:best=v;bp=path
  if v>alpha:alpha=v
  if alpha>=beta:break
 if a0<best<beta:TT[key]=(depth,best,0,bp)
 return best
def root(b,t,nocap):
 global nodes,TT;nodes=0;TT={}
 moves=gen(b,t);best=moves[0][0]
 for depth in range(1,17):
  try:
   alpha=-10**6;cur=best
   for path,nb,iscap in sorted(moves,key=lambda m:(m[0]!=best,-len(m[0]))):
    v=-search(nb,1-t,depth-1,-10**6,-alpha,0 if iscap else nocap+1,1)
    if v>alpha:alpha=v;cur=path
   best=cur
  except Abort:break
  if alpha>90000:break
 return best
def choose(g):
 p=g["position"].split();t=0 if p[1]=="b"else 1
 B=[0,0,0,0];d={"b":0,"B":1,"w":2,"W":3}
 for i,c in enumerate(p[0]):
  if c in d:B[d[c]]|=1<<i
 b=tuple(B);moves=gen(b,t)
 path=moves[0][0]if len(moves)==1 else root(b,t,int(p[2]))
 mv="".join(NAME[i]for i in path);legal=g.get("legal_moves")or[]
 return mv if not legal or mv in legal else legal[0]
def post(p,d):
 r=urllib.request.Request(U+p,data=json.dumps(d).encode(),headers={"Content-Type":"application/json"})
 return json.load(urllib.request.urlopen(r,timeout=120))
def main():
 while True:
  g=post("/game",{})
  if g.get("status")=="done":return
  while g.get("status")=="your_move":g=post("/move",{"game":g["game"],"move":choose(g)})
if __name__=="__main__":main()
