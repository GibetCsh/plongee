// node cmp_multi.js [cas.json reference.json]
const fs=require('fs'),{planDive}=require('./deco.js');
const [cases,ref]=[process.argv[2]||'cases_multi.json',process.argv[3]||'dtm.json'].map(f=>JSON.parse(fs.readFileSync(f)));
let ok=0,skip=0;
cases.forEach((c,i)=>{
 if(ref[i].skip){skip++;return}
 const r=planDive({surf:1.01325,barPerM:0.09985,asc:10,desc:20,gfLo:c.gf[0]/100,gfHi:c.gf[1]/100,levels:c.levels.map(([depth,time])=>({depth,time})),
  bottom:{o2:c.bottom[0]/100,he:c.bottom[1]/100},deco:c.deco.map(([o,h,s])=>({o2:o/100,he:h/100,sw:s}))});
 const txt=stops=>stops.map(s=>s.join(':')).join(' ');
 const mine=r.error?`refus niveau ${r.level+1}, palier a ${Math.round(r.blocked)}`:txt(r.stops.map(s=>[Math.round(s.depth),s.time]))+' RT '+r.runtime.toFixed(1);
 const x=ref[i],theirs=x.blocked?`refus niveau ${x.blocked[0]+1}, palier a ${x.blocked[1]}`:txt(x.stops)+' RT '+x.rt.toFixed(1);
 // durée totale à 0,1 min près (arrondi d'affichage)
 const same=mine===theirs||(!r.error&&!x.blocked&&txt(r.stops.map(s=>[Math.round(s.depth),s.time]))===txt(x.stops)&&Math.abs(r.runtime-x.rt)<=0.1);ok+=same;
 if(!same||cases.length<=20)console.log((same?'OK  ':'DIFF')+' '+c.name+'\n   moi  '+mine+'\n   DT   '+theirs);
});
console.log(`${ok} identiques sur ${cases.length-skip}${skip?` (${skip} non calculables par DecoTengu)`:''}`);
