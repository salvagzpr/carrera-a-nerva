// Casas de La Puebla descritas una a una (fuente/calles/*.txt). Aquí se lee esa descripción y se reparte a lo ancho de cada pared real.
// Línea: x,z | muro(+pilastras)(/muro de arriba) | zócalo | recercado | bajo | plantas de arriba separadas por / | remate | rótulo@fondo,letra
import {M,mezcla,via,lim} from './mapa.js';
import {CASAS} from './casas-puebla.js';
const MUR={w:'#fefdfa',c:'#f3e5c4',C:'#ecd3a2',y:'#e7bb5a',b:['lad','#dfc494'],B:['lad','#d8ad6a'],l:['lad','#bb6844'],L:['lad','#d49c72'],k:['lad','#f6f4ee'],g:'#d3d3ce',q:['roto','#efe8d8'],H:['hor','#b8b4ab'],T:['tos','#cfa474'],D:['pie','#8f7664'],v:['azu','#a9c97a'],p:['azu','#cfbb9e'],o:'#cf8f3c'},
 ZOC={m:['mar','#dcd3c1'],t:['gra','#b88d6e'],g:['gra','#a8a6a3'],G:['gra','#63605f'],l:['lad','#bb764c'],s:['sev'],a:['azu','#8b9196'],p:['azu','#d3bd9a'],P:['pie','#a98d6c'],k:['gra','#37363a'],r:['pin','#b25a42'],y:['pin','#d59a40'],c:['pin','#dfcca4']},
 MAR={y:'#d89b3e',c:'#e6cf9f',s:'#cb875e',l:['lad','#bb7a50'],p:'#ebe2ce',b:['gra','#7a4a3c'],a:['sev'],w:'#fcfbf7',g:'#bcbfbf',P:['pie','#a98d6c'],r:'#b25a42'},
 COL={1:'#4a2a1a',2:'#a8692f',3:'#25402f',4:'#1c1d20',5:'#eceae2',6:'#2f5597',7:'#85898c',8:'#87452f'};
const lee=(t,c)=>t[0]=='#'?t:t[0]=='A'&&t[1]=='#'?['azu',t.slice(1)]:c[t]||null;
/* anchura, arranque, alto de cada cosa */
const BAJO={v:[1.05,.95,1.25],V:[1.05,.5,1.95],w:[1.5,.95,1.25],W:[1.6,.5,1.9],n:[1.1,.95,1.2],p:[.98,0,2.3],P:[1.35,0,2.5],h:[1,0,2.3],H:[1.7,0,2.6],g:[2.7,0,2.4],G:[2.7,0,2.4],K:[2.5,0,2.5],k:[2.3,0,2.45],E:[2.3,.32,2.2],x:[.7]},
 ALTO={b:[1.05,0,2.1,1.65],B:[1.5,0,2.1,2.5],d:[1.05,0,2.1],v:[1.05,.85,1.25],V:[1.05,.45,1.75],n:[1.15,.85,1.2],w:[1.5,.85,1.25],C:[1.9,-.1,2.35],o:[.6,1.15,.6],D:[1.6,0,2.1],E:[2.2,0,2.1],x:[.7]};
const trocea=s=>{const l=[];let g=0,G=0;for(const m of s.matchAll(/([A-Za-z()])(\d?)(?:\^(\d?))?/g)){if(m[1]=='('){g=++G;continue}if(m[1]==')'){g=0;continue}l.push({t:m[1],c:COL[m[2]],toldo:m[3]!=null?COL[m[3]]||'#3c4044':0,g})}return l};
const FI=CASAS.split('\n').map(s=>{const[k,mu,zo,ma,ba,al,re,ro]=s.split('|'),[x,z]=k.split(',').map(Number),[m0,pil]=mu.split('+'),[mB,mA]=m0.split('/'),R=/[RB]$/.exec(re)?.[0],c=re.replace(/[RB]$/,'');return{x,z,mB:lee(mB,MUR),mA:mA?lee(mA,MUR):0,pil:pil?lee(pil,MAR):0,zo:zo[0]=='#'?['pin',zo]:lee(zo,ZOC)||0,ma:lee(ma,MAR),ba:trocea(ba),al:al?al.split('/').map(trocea):[],re:c,R,ro:ro?{t:ro.split('@')[0],c:ro.split('@')[1].split(',')}:0}});
for(const f of FI)for(const l of[f.ba,...f.al])for(const q of l)if(!(l==f.ba?BAJO:ALTO)[q.t]){console.warn("letra",q.t,f.x,f.z);q.t="x"}
for(const f of FI)if(f.mA){const t=f.mB;f.mB=f.mA;f.mA=t}/* en el texto va «arriba/abajo» */
export const BARES=/BAR|TAPAS|ESQUINA|CASA JUAN|CAFET|PEÑA|TABERNA/;
export const ROTULOS=FI.filter(f=>f.ro).map(f=>f.ro);
/* las que no se han descrito se parecen a las que sí: se sortean entre las del mismo porte */
const TIPO={};for(const f of FI){const a=f.ba.reduce((s,q)=>s+BAJO[q.t][0]+.5,0);if(f.ba.every(q=>q.t=='x')||f.ro||f.mB?.[0]=='roto'||f.mB?.[0]=='hor'||f.mB?.[0]=='tos'||f.mB?.[0]=='pie')continue;(TIPO[Math.min(2,f.al.length)]??=[]).push({f,a})}
/* Barrios de casas en hilera: cada uno con su manera. [x0,x1,z0,z1,modelos] */
const mod=s=>{const[mu,zo,ma,ba,al,re]=s.split('|'),[m0,pil]=mu.split('+'),[a,b]=m0.split('/');return{mB:lee(b||a,MUR),mA:b?lee(a,MUR):0,pil:pil?lee(pil,MAR):0,zo:zo[0]=='#'?['pin',zo]:lee(zo,ZOC)||0,ma:lee(ma,MAR),ba:trocea(ba),al:al?al.split('/').map(trocea):[],re:re.replace(/[RB]$/,''),R:/[RB]$/.exec(re)?.[0],ro:0}};
const BARRIO=[[-620,-185,-470,-90,['#ecc9a4|#c98f6a|p|H|B|m','#e5a868|-|y|H|n|m','w|#9a4a34|c|Hw|nb|mB','#efe0bc|c|p|wH|vn|m','#b8342f|-|w|Hw|vn|m','#ecd08c|-|p|H|b|mB','#e9bfa0|#c98f6a|p|w|nn|t','#f0e6cf|p|p|H8|n|m','#e8c070|#7a3f2a|c|g8|n|m','#e3b694|l|s|wH|nn|m']],
 [-400,-150,-720,-470,['w|l|l|wP1|nn|mR','w+#6b4030|#6b4030|b|Vp1|nn|mR','w/D|-|g|vp5|nn|m','w|c|0|p2V|nn|m','A#cbb094|-|0|vH|nn|t','w|m|0|h7V|nb|mR','#ecc4a4|m|r|Vh4|xB|m','w+#b5533c|m|s|Vp8|bn|mR','w+#b5533c|#b5533c|s|vh4|(dd)|R','#efe2cc|l|l|Vh4|bb|m','#e9dcc4|k|g|Vh|b|m','w|k|g|vh4|(dd)|mR','#c9c8c4+#8a8d90|s|0|vp2|vv|m','#cdb49a|g|l|V|n|mR','w|#7a4a34|b|vp|nn|r','w|P|0|v|nn|m','w|g|p|vp1|nn|m','w|#7a4a34|r|vp2|vv|r','w|t|s|vp1|(dd)|s','#efe6d2|m|c|Vp8|b|m']],
 [-620,-185,-90,300,['w|-|y|wp1|vn|t','w|-|y|pn|nn|t','w|-|r|nh|vn|t','w|l|0|VhV|vn|t','w|m|0|Vh|(dd)|t','#e0b469|l|0|Vp|nb|t','w|-|y|wh|nv|t']]].map(b=>[...b.slice(0,4),b[4].map(mod)]);
const PISO=[['w|l|0|nnxhxnn|nnxnxnn/nnxnxnn/nnxnxnn|m'],['w|m|0|vvxhxvv|(dd)xnx(dd)/(dd)xnx(dd)/(dd)xnx(dd)|m'],['b|-|0|vvhvv|(dd)v(dd)/(dd)v(dd)/(dd)v(dd)|m'],['c|t|0|EhKE|(dd)x(dd)/(dd)x(dd)/(dd)x(dd)|m'],['l|g|0|vvhvv|nbnbn/nbnbn/nbnbn|b']].map(([s])=>{const[mu,zo,ma,ba,al,re]=s.split('|');return{mB:lee(mu,MUR),mA:0,pil:0,zo:lee(zo,ZOC),ma:0,ba:trocea(ba),al:al.split('/').map(trocea),re,R:0,ro:0}});
const PUB={mB:'#fbf7ec',mA:0,pil:0,zo:['lad','#bb764c'],ma:0,ba:trocea('wwHww'),al:[trocea('wwwww'),trocea('wwwww')],re:'m',R:0,ro:0};
export const CALLES=new Set();
/** A cada edificio, su ficha. */
export function asigna(M){const mapa=new Map(),G=new Map(),g=(x,z)=>Math.round(x/16)*1e4+Math.round(z/16);for(const o of M.edif){const k=g(o.x,o.z);G.get(k)?.push(o)??G.set(k,[o])}
  for(const f of FI){let b=null,d=9;for(let i=-16;i<17;i+=16)for(let j=-16;j<17;j+=16)for(const o of G.get(g(f.x+i,f.z+j))||[]){const q=Math.abs(o.x-f.x)+Math.abs(o.z-f.z);if(q<d){d=q;b=o}}if(b)mapa.set(b,f)}
  let n=0;for(const o of M.edif){if(o.fr||o.s==4&&!mapa.has(o)||o.s==5||o.x<-1260&&!mapa.has(o))continue;let f=mapa.get(o);const h=mezcla(o.x*10|0,o.z*10|0,11)>>>0,P=o.p,m=P.length/2,L=i=>{const k=(i+1)%m;return Math.hypot(P[k*2]-P[i*2],P[k*2+1]-P[i*2+1])};let mj=-1,lm=0;for(let i=0;i<m;i++)if(o.fl[i]=='1'&&L(i)>lm){lm=L(i);mj=i}if(mj<0)continue;
    if(f)n++;else if(o.s==3)f=PISO[h%5==4?4:(mezcla(o.x/60|0,o.z/60|0,3)>>>0)%4];else if(o.s==6)f=PUB;else if(o.f==2&&BARRIO.some(b=>o.x>b[0]&&o.x<b[1]&&o.z>b[2]&&o.z<b[3]&&(f=b[4][h%b[4].length])));else{const l=TIPO[Math.min(2,o.f-1)];let b=1e9;for(let k=0;k<7;k++){const c=l[(h+k*7919)%l.length],q=Math.abs(c.a-lm)+k*.25;if(q<b){b=q;f=c.f}}}
    if(f.re=='A'&&o.te)o.te={...o.te,t:false,h:o.te.mi,pre:.9};/* almenas: pretil, no alero */o.fi=f;o.fiP=mj;o.fr=[];for(let i=0;i<m;i++)if(o.fl[i]=='1'&&L(i)>2)o.fr[i]=[[0,1,{rec:f,pral:i==mj||L(i)>lm*.9,exacta:mapa.has(o),W:L(i)},0,L(i)]];o.ci=mj;o.hf=4;
    /* en las esquinas, el azulejo con el nombre de la calle */const nom=o.fr.map((l,i)=>{if(!l)return'';const k=(i+1)%m;return via((P[i*2]+P[k*2])/2,(P[i*2+1]+P[k*2+1])/2,15,c=>c.nom)?.c.nom||''}),dis=new Set(nom.filter(Boolean));if(dis.size>1)nom.forEach((v,i)=>{if(v&&L(i)>3.2&&o.s<4){o.fr[i][0][2].calle=v;CALLES.add(v)}})}return n}
const marco=m=>m?Array.isArray(m)?[...m,.14]:[m,.12]:0;
/** Ficha de fachada (la que entiende js/muros.js) para una pared de W metros de ancho y H de alto. */
export function ficha(rc,W,H){const f=rc.rec,h=mezcla(W*100|0,H*100|0,f.ba.length+(f.x||0))>>>0,ma=marco(f.ma),hu=[];let ba=f.ba,al=f.al;
  if(!rc.pral){/* la otra cara de una esquina: unas ventanas a juego */const k=Math.max(1,Math.round(W/3.4));ba=Array.from({length:k},(_,i)=>({t:'vV'[h>>>i&1],g:0}));al=al.map(()=>Array.from({length:k},(_,i)=>({t:'vvb'[(h>>>i*2)%3],g:0})))}
  const pos=(l,T)=>{let a=0;for(const q of l)a+=T[q.t][0];let rep=1;const nat=a+l.length*.75;if(!rc.exacta&&W>nat*1.7||W>nat*2.6)rep=Math.max(1,Math.round(W/Math.max(nat,5)));let R=[];for(let i=0;i<rep;i++)R.push(...l.map(q=>({...q,g:q.g?q.g+i*9:0})));a*=rep;let n=R.length;while((a+n*.3>W-.3)&&n>1){/* no cabe: fuera huecos vacíos y luego lo último */let i=R.findIndex(q=>q.t=='x');if(i<0)i=n-1;a-=T[R[i].t][0];R.splice(i,1);n--}const g=(W-a)/(n+.6);let x=g*.8;return R.map(q=>{const w=Math.min(T[q.t][0],W-.5),o={...q,w,c0:x+w/2};x+=w+g;return o})};
  const nf=al.length,y1=nf?lim(H-.5,3,nf*2.95+3.4)/(nf+1)*1.03:H,B=pos(ba,BAJO),col=(q,d)=>q.c||d,ptas=['#5a311d','#4a2a1a','#6b3b20','#3c2a20','#70452a'],pc=ptas[h%5];
  for(const q of B){const[,y,a]=BAJO[q.t],c=q.c0/W,t=q.t;if(t=='x')continue;const o={marco:ma||undefined,toldo:q.toldo||undefined};
    if('vVwW'.includes(t))hu.push(['v',c,q.w,y,a,{...o,reja:1,car:q.c,pc:q.c}]);else if(t=='n')hu.push(['v',c,q.w,y,a,{...o,pc:q.c}]);else if(t=='p'||t=='P')hu.push(['p',c,q.w,0,a,{...o,c:col(q,pc)}]);else if(t=='h'||t=='H')hu.push(['p',c,q.w,0,a,{...o,c:col(q,'#1d1f22'),hierro:1}]);
    else if('gGKk'.includes(t))hu.push(['g',c,q.w,0,Math.min(a,H-.5),{marco:ma||undefined,c:col(q,t=='g'?'#5d3b26':'#9a9ea0'),pz:t=='K'?'gla'+h%2:t=='k'?'gse0':undefined}]);else if(t=='E'){if(f.ro&&BARES.test(f.ro.t))hu.push(['e',(q.c0-.6)/W,1.1,0,2.45,{...o,toldo:0,pz:'bar0'}],['e',(q.c0+.62)/W,1.1,0,2.45,{...o,pz:'bar0',tc:q.c0/W,tw:q.toldo?Math.max(2.6,Math.min(W-.3,f.ro.t.length*.235)):0}]);else hu.push(['e',c,q.w,y,a,{...o,c:col(q,'#3a3d40')}])}}
  const filas=[];for(let k=0;k<nf+2;k++){const y=y1+k*2.95;if(y+2.45>H)break;if(k<nf)filas.push([y,al[k]]);else if(nf)filas.push([y,al[nf-1]])}
  for(const[y,l]of filas){const G={};for(const q of pos(l,ALTO)){const[,dy,a,bal]=ALTO[q.t],c=q.c0/W;if(q.t=='x')continue;const o={marco:ma||undefined,pc:q.c};if(q.g){const e=G[q.g]??=[1e9,-1e9];e[0]=Math.min(e[0],q.c0-q.w/2);e[1]=Math.max(e[1],q.c0+q.w/2)}
      if(q.t=='C')hu.push(['m',c,q.w,y+dy,a,{c:q.c||'#26282b'}]);else hu.push(['v',c,q.w,y+dy,a,{...o,reja:q.t=='V'?1:0,bal:bal&&!q.g?bal:undefined}])}
    for(const e of Object.values(G))hu.push(['b',(e[0]+e[1])/2/W,e[1]-e[0]+.8,y])}
  const rc2={m:['mold'],b:['banda'],l:['lad','#bb764c'],t:['teja'],y:['banda','#d89b3e'],s:['banda','#cb875e'],r:['banda','#b25a42'],a:['rombos'],P:['lad','#bb764c'],A:['almena','#f4f2ea']}[f.re[0]]||(f.re[0]=='#'?['banda',f.re]:undefined),oro=MAR.c;
  if(rc2&&!rc2[1]&&rc2[0]!='teja')rc2[1]=typeof f.ma=='string'?f.ma:typeof f.mB=='string'?f.mB:'#efe6d2';
  return{h:0,muro:f.mB,franja:f.mA?[y1-.15,f.mA]:undefined,zoc:f.zo?[.82+h%4*.09,...f.zo]:undefined,hu,cor:rc2,pil:f.pil||undefined,ro:rc.pral&&f.ro||undefined,calle:rc.calle,y1}}
