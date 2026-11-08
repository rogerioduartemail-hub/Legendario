const fs=require('fs');
function fmt(t){t=Math.max(0,t);const h=Math.floor(t/3600),m=Math.floor(t%3600/60),s=Math.floor(t%60),ms=Math.round((t-Math.floor(t))*1000);return `${String(h).padStart(2,'0')}:${String(m).padStart(2,'0')}:${String(s).padStart(2,'0')},${String(ms%1000).padStart(3,'0')}`;}
function write(f,cues){fs.writeFileSync(f,cues.filter(c=>c.e>0).sort((a,b)=>a.s-b.s).map((c,i)=>`${i+1}\n${fmt(c.s)} --> ${fmt(c.e)}\n${c.t}\n`).join('\n'));}
function rnd(seed){let x=seed>>>0;return()=>{x=(x*1664525+1013904223)>>>0;return x/4294967296;};}
for(const ep of (process.argv[2]?process.argv[2].split(','):['ep1','ep2'])){
  const T=JSON.parse(fs.readFileSync(`real/${ep}/truth.json`));const truth=T.cues.map(([s,e],i)=>({s,e,t:'Line '+(i+1)}));
  const gaps=truth.slice(1).map((c,i)=>({t:(truth[i].e+c.s)/2,g:c.s-truth[i].e})).filter(x=>x.g>=3);
  const near=x=>gaps.reduce((a,b)=>Math.abs(b.t-x)<Math.abs(a.t-x)?b:a).t;const c1=near(T.D/3),c2=near(2*T.D/3);
  const pw=t=>t<c1?2.0:t<c2?4.5:1.0;const R=rnd(3);
  const junk=[];for(let i=0;i<10;i++){const t=R()*T.D;junk.push({s:t,e:t+2,t:i%2?'♪ La la la ♪':'[SIRENE]'});}junk.push({s:1,e:3.5,t:'Subtitles by www.OpenSubtitles.org'});
  write(`real/${ep}/piece.srt`,[...truth.map(c=>({...c,s:c.s-pw(c.s)+12,e:c.e-pw(c.s)+12})),...junk]);
  const k=25/23.976;write(`real/${ep}/rate.srt`,truth.map(c=>({...c,s:(c.s+1.2)/k,e:(c.e+1.2)/k})));
  write(`real/${ep}/ok.srt`,truth);
  const R2=rnd(99);let t=5;write(`real/${ep}/wrong.srt`,truth.map(c=>{const d=c.e-c.s;const s=t;t+=d+R2()*4;return {s,e:s+d,t:c.t};}));
  fs.writeFileSync(`real/${ep}/truth_cues.json`,JSON.stringify(truth));
}
console.log('ok');
