import json,sys,decotengu
from decotengu.model import ZH_L16C_GF
class C(ZH_L16C_GF):
    N2_A=(1.1696,)+ZH_L16C_GF.N2_A[1:]; N2_HALF_LIFE=(5.0,)+ZH_L16C_GF.N2_HALF_LIFE[1:]
    HE_A=(1.6189,)+ZH_L16C_GF.HE_A[1:]; HE_HALF_LIFE=(1.88,)+ZH_L16C_GF.HE_HALF_LIFE[1:]
    N2_B=(0.5578,)+ZH_L16C_GF.N2_B[1:]; HE_B=(0.4770,)+ZH_L16C_GF.HE_B[1:]
last6=len(sys.argv)>1
out=[]
for c in json.load(open('cases.json')):
    e=decotengu.create(); e.model=C(); e.model.gf_low=c['gf'][0]/100; e.model.gf_high=c['gf'][1]/100
    e.last_stop_6m=last6
    e.add_gas(0,*c['bottom'])
    for o2,he,sw in c['deco']: e.add_gas(sw,o2,he)
    steps=list(e.calculate(c['depth'],c['time']))
    out.append({'name':c['name'],'stops':[(int(s.depth),int(s.time)) for s in e.deco_table],'rt':round(steps[-1].time,1)})
print(json.dumps(out))
