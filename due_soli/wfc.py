"""Wave Function Collapse generico (tile + bordi compatibili, entropia minima, propagazione, ripartenza)."""
import random, math
DIR=[(0,1),(1,0),(0,-1),(-1,0)]  # N E S O
def wfc(w,h,tiles,ok,fissi=None,seme=1,tentativi=400,avvolgi=False):
    """tiles: {nome:(bordi N,E,S,O, peso)}; ok(a,b)->bool; fissi: {(x,y): insieme di nomi ammessi}"""
    nomi=list(tiles)
    comp=[{a:{b for b in nomi if ok(tiles[a][0][d],tiles[b][0][(d+2)%4])} for a in nomi} for d in range(4)]
    for t in range(tentativi):
        r=random.Random(seme*1000+t); onda={(x,y):set(nomi) for x in range(w) for y in range(h)}
        coda=[]
        for c,s in (fissi or {}).items(): onda[c]&=set(s); coda.append(c)
        def propaga(coda):
            while coda:
                c=coda.pop()
                for d,(dx,dy) in enumerate(DIR):
                    v=(c[0]+dx,c[1]+dy)
                    if v not in onda: continue
                    amm=set().union(*(comp[d][a] for a in onda[c])); nuovo=onda[v]&amm
                    if not nuovo: return False
                    if nuovo!=onda[v]: onda[v]=nuovo; coda.append(v)
            return True
        buono=propaga(coda)
        while buono:
            aperte=[c for c in onda if len(onda[c])>1]
            if not aperte: return {c:next(iter(s)) for c,s in onda.items()},t
            def H(c):
                p=[tiles[a][1] for a in onda[c]];S=sum(p);return math.log(S)-sum(q*math.log(q) for q in p)/S+r.random()*1e-3
            c=min(aperte,key=H); l=sorted(onda[c]); onda[c]={r.choices(l,[tiles[a][1] for a in l])[0]}
            buono=propaga([c])
    raise RuntimeError("WFC: nessuna soluzione")
# --- città: r strada, s bordo marciapiede, F facciata, n interno isolato
def rot(b,k): return tuple(b[(i-k)%4] for i in range(4))
def tiles_citta():
    T={}
    for n,b,p,ks in (("dritta",("r","s","r","s"),3,(0,1)),("curva",("r","r","s","s"),.5,range(4)),("ti",("r","r","s","r"),.5,range(4)),("incrocio",("r","r","r","r"),.25,(0,)),
                     ("casa",("F","n","n","n"),5,range(4)),("angolo",("F","F","n","n"),2,range(4)),("cortile",("n","n","n","n"),1.2,(0,)),("parco",("p","p","p","p"),.35,(0,))):
        for k in ks: T[f"{n}{k}"]=(rot(b,k),p)
    return T
_ok={frozenset("r"),frozenset("sF"),frozenset("n"),frozenset("sn"),frozenset("sp"),frozenset("np"),frozenset("p")}
def ok_citta(a,b): return frozenset((a,b)) in _ok
def citta(w=9,h=11,seme=4,cx=4):
    T=tiles_citta(); f={(cx,y):["dritta0"] if y not in (0,h-3) else ["dritta0","incrocio0"] for y in range(h)}
    f[(cx,h-3)]=["incrocio0"]
    for y in range(1,h-3):
        f[(cx-1,y)]=["casa1","angolo0","angolo1"]; f[(cx+1,y)]=["casa3","angolo2","angolo3"]
    return wfc(w,h,T,ok_citta,f,seme)
# --- facciata: moduli finestra. bordi verticali = colonna continua, orizzontali = balcone che prosegue
def facciata(cols,piani,seme,negozi=False):
    T={"porta":(("x","m","t","m"),1),"vetrina":(("x","v","t","v"),1.2),"vetrinafine":(("x","m","t","v"),1),"vetrinaini":(("x","v","t","m"),1),"fin_terra":(("x","m","t","m"),2.2),
       "finestra":(("x","m","x","m"),2.6),"persiane":(("x","m","x","m"),2.4),"balcone":(("x","m","x","m"),1.1),"balc_sx":(("x","b","x","m"),.9),"balc_dx":(("x","m","x","b"),.9),"cieca":(("x","m","x","m"),.25),"panni":(("x","m","x","m"),.5)}
    terra=["porta","fin_terra"]+(["vetrina","vetrinafine","vetrinaini"] if negozi else []); su=[t for t in T if T[t][0][2]!="t"]
    f={(x,y):(terra if y==0 else su) for x in range(cols) for y in range(piani)}
    r=random.Random(seme); f[(r.randrange(cols),0)]=["porta"]
    for y in range(piani):  # bordi chiusi ai lati
        f[(0,y)]=[t for t in f[(0,y)] if T[t][0][3]=="m"]; f[(cols-1,y)]=[t for t in f[(cols-1,y)] if T[t][0][1]=="m"]
    # niente due pannelli uguali con balcone uno sopra l'altro disallineati: gestito dai pesi
    return wfc(cols,piani,T,lambda a,b:a==b or {a,b}=={"x","t"},f,seme)[0]
if __name__=="__main__":
    g,t=citta(); print("tentativo",t)
    S={"dritta0":"│","dritta1":"─","curva0":"└","curva1":"┌","curva2":"┐","curva3":"┘","ti0":"┴","ti1":"├","ti2":"┬","ti3":"┤","incrocio0":"┼","cortile0":"·","parco0":"♣"}
    for y in range(10,-1,-1): print("".join(S.get(g[(x,y)],"▲▶▼◀"[int(g[(x,y)][-1])]) for x in range(9)))
    print(facciata(4,4,3,True))
