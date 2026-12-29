"""Tempi: segmenti della voce (dalle pause) -> orologio del film -> inquadrature."""
SEG=[(0,2.23,"Il giorno in cui apparvero due soli,"),(2.67,3.86,"il mondo si fermò."),(4.31,5.52,"Si fermò la pioggia,"),(5.86,6.65,"a mezz'aria."),(7.09,8.56,"Si fermarono gli uccelli."),(8.96,10.56,"E si fermò anche il bambino,"),(10.85,11.96,"in mezzo alla strada,"),(12.42,14.09,"con un piede ancora per aria."),(14.55,15.92,"Poteva solo guardare."),(16.35,18.54,"E davanti a lui, dall'altra parte,"),(18.97,19.91,"c'era il suo papà."),(20.32,23.29,"Il secondo giorno, papà aveva fatto un passo."),(23.77,24.40,"Uno solo."),(24.90,25.91,"Il terzo giorno,"),(26.19,26.78,"un altro."),(27.21,28.86,"Il bambino non aveva fame,"),(29.17,30.18,"non aveva freddo."),(30.59,31.66,"Contava i passi."),(32.08,35.47,"Il quinto giorno vide che papà aveva la bocca aperta."),(35.90,36.93,"Forse cantava."),(37.34,39.83,"Il settimo giorno vide i suoi occhi."),(40.29,42.52,"Non aveva mai visto papà piangere."),(42.94,45.53,"Il nono giorno, papà aprì le braccia."),(45.95,47.20,"«Viene ad abbracciarmi»,"),(47.56,48.53,"pensò il bambino."),(48.95,50.64,"E aspettò l'ultimo passo,"),(51.03,52.43,"il più bello di tutti."),(52.83,53.98,"Il decimo giorno,"),(54.27,55.13,"papà arrivò."),(55.57,57.57,"Le sue mani gli toccarono il petto…"),(58.02,58.83,"e spinsero."),(59.19,61.87,"I due soli erano i fari di un furgone."),(62.24,64.94,"Dieci giorni erano durati un secondo."),(65.35,67.09,"E papà li aveva usati tutti,"),(67.42,68.49,"per arrivare da lui."),(68.92,71.29,"Ancora oggi, prima di attraversare,"),(71.66,73.12,"il bambino apre la mano."),(73.55,75.0,"E aspetta un passo.")]
RIV=4.6
def sposta(i):
    s=1.0
    if i>=30: s+=.55
    if i>=31: s+=RIV+1.5
    if i>=32: s+=.5
    if i>=35: s+=1.0
    if i>=37: s+=.4
    return s
T=[(a+sposta(i),b+sposta(i),t) for i,(a,b,t) in enumerate(SEG)]
def meta(i): return (T[i-1][1]+T[i][0])/2
R0=T[30][1]+.05
# (nome, inizio, fine, fps di rendering)
_c=[("s01",0),("s02",meta(2)),("s03",meta(5)),("s04",meta(7)),("s05",meta(9)),("s06",T[11][0]+1.35),("s07",meta(13)+.35),("s08",meta(15)),("s09",meta(17)),("s10",meta(18)),("s11",meta(20)),("s12",meta(22)),("s13",meta(25)),("s14",meta(27)),("s15",meta(30)),("s16",R0),("s17",R0+RIV+.9),("s18",meta(32)),("s19",meta(35)-.3)]
FINE=T[37][1]+3.2
FPSR={"s16":24,"s17":12,"s18":12}
SHOT=[(n,a,(_c[i+1][1] if i+1<len(_c) else FINE),FPSR.get(n,8)) for i,(n,a) in enumerate(_c)]
GIORNO={"s06":2,"s07":3,"s10":5,"s11":7,"s12":9,"s14":10}
if __name__=="__main__":
    tot=0
    for n,a,b,f in SHOT: k=int((b-a)*f)+2; tot+=k; print(n,round(a,2),round(b,2),round(b-a,2),k)
    print("durata",FINE,"fotogrammi",tot)
