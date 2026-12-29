from kit import *
import scena as S
def grembiule(m,K,col="crema"):
    def g(pz,T,F):
        bm=bmesh.new(); S._ell(bm,Matrix(),(0,-.115,1.06),(.125,.085,.24)); S._ell(bm,Matrix(),(0,-.135,.84),(.165,.115,.24)); S._ell(bm,Matrix(),(0,-.12,.95),(.150,.105,.24)); F("grem",bm,K[col],.014,8); bm=bmesh.new()
        for s in(1,-1):
            for i in range(20): a,b=[k/20*6.283 for k in(i,i+1)]; cap(bm,[T@V((s*.047+.034*math.cos(q),-.142,.043+.032*math.sin(q))) for q in(a,b)],[.004,.004])
        F("occhiali",bm,m["oro"],0)
    return g
def berretto(m):
    def g(pz,T,F):
        bm=bmesh.new(); S._ell(bm,T,(0,.0,.17),(.165,.165,.045)); S._ell(bm,T,(0,.01,.13),(.132,.135,.045)); F("cappello",bm,m["bianco"],.008); bm=bmesh.new(); S._ell(bm,T,(0,-.12,.105),(.10,.08,.012)); F("visiera",bm,m["nero"],0)
        bm=bmesh.new(); S._ell(bm,T,(0,-.165,.165),(.022,.012,.026)); [S._ell(bm,Matrix(),(0,-.155+.004*i,1.38-i*.075),(.011,.008,.011)) for i in range(4)]; F("stemma",bm,m["oro"],0)
        bm=bmesh.new(); [cap(bm,[T@V((s*.004,-.148,-.036)),T@V((s*.05,-.132,-.046))],[.013,.005]) for s in(1,-1)]; F("baffo",bm,m["nero"],0)
    return g
def paletta(m): return lambda pz,T,F:None
def crema_gel(m,K):
    def g(pz,T,F):
        bm=bmesh.new(); S._ell(bm,Matrix(),(0,-.115,1.06),(.125,.085,.24)); S._ell(bm,Matrix(),(0,-.135,.84),(.165,.115,.24)); S._ell(bm,Matrix(),(0,-.12,.95),(.150,.105,.24)); F("grem",bm,K["menta"],.014,8)
        bm=bmesh.new(); S._ell(bm,T,(0,.0,.16),(.128,.128,.05)); S._ell(bm,T,(0,.01,.21),(.125,.11,.045)); F("bustina",bm,m["bianco"],.008)
        bm=bmesh.new()
        for s in(1,-1): cap(bm,[T@V((s*.004,-.146,-.032)),T@V((s*.045,-.138,-.040)),T@V((s*.082,-.112,-.018))],[.016,.013,.004])
        F("baffi",bm,m["nero"],0)
    return g
