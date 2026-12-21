# Référence multi-niveaux : les tissus de DecoTengu sont chargés niveau par niveau, puis son propre calcul de remontée est lancé.
import json,sys,decotengu
from decotengu.model import ZH_L16C_GF
class C(ZH_L16C_GF):
    N2_A=(1.1696,)+ZH_L16C_GF.N2_A[1:]; N2_HALF_LIFE=(5.0,)+ZH_L16C_GF.N2_HALF_LIFE[1:]
    HE_A=(1.6189,)+ZH_L16C_GF.HE_A[1:]; HE_HALF_LIFE=(1.88,)+ZH_L16C_GF.HE_HALF_LIFE[1:]
    N2_B=(0.5578,)+ZH_L16C_GF.N2_B[1:]; HE_B=(0.4770,)+ZH_L16C_GF.HE_B[1:]
def engine(c):
    e=decotengu.create(); e.model=C(); e.model.gf_low=c['gf'][0]/100; e.model.gf_high=c['gf'][1]/100
    e.add_gas(0,*c['bottom'])
    for o2,he,sw in c['deco']: e.add_gas(sw,o2,he)
    return e
def ascent(e,s):
    del e.deco_table[:]
    for x in e._dive_ascent(s,list(e._gas_list)): last=x
    return [(round(k.depth),int(k.time)) for k in e.deco_table],last.time
out=[]
for c in json.load(open(sys.argv[1] if len(sys.argv)>1 else 'cases_multi.json')):
    e=engine(c); g=e._gas_list[0]; blocked=None
    s=e._step_start(e.surface_pressure,g); d=0
    for i,(to,t) in enumerate(c['levels']):
        if i and to<d:
            # premier palier de DecoTengu depuis ce niveau, sans gaz de déco : un niveau au-dessus doit être refusé
            try: st,_=ascent(engine(dict(c,deco=[])),s)
            except ZeroDivisionError: st=[]
            if st and st[0][0]>to>st[0][0]-3: # niveau entre deux paliers : plafond de DecoTengu à l'arrivée au palier
                x=e._step_next_ascent(s,(d-st[0][0])/e.ascent_rate,g) if d>st[0][0] else s
                if e.model.ceiling_limit(x.data,e.model.gf_low)<=e._to_pressure(to): st=[]
            if st and st[0][0]>to: blocked=[i,st[0][0]]; break
        tt=abs(to-d)/(e.descent_rate if to>d else e.ascent_rate)
        if tt: s=(e._step_next_descent if to>d else e._step_next_ascent)(s,tt,g)
        s=e._step_next(s,t-tt if i==0 else t,g); d=to
    if blocked: out.append({'name':c['name'],'blocked':blocked}); continue
    try: st,rt=ascent(e,s)
    except ZeroDivisionError: out.append({'name':c['name'],'skip':1}); continue # DecoTengu ne sait pas partir d'un premier palier à 3 m ou moins
    out.append({'name':c['name'],'stops':st,'rt':round(rt,1)})
print(json.dumps(out))
