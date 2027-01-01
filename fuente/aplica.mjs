// Monta una aplicación aparte con un solo mapa a partir de este motor. Uso: node fuente/aplica.mjs puebla <carpeta de destino> [--venta]
// Aquí se prueba; allí se vende. En el destino no se toca nada a mano: se cambia aquí y se vuelve a montar.
import fs from 'fs';import path from 'path';
const[, ,id,dest,...op]=process.argv,O=new URL('../',import.meta.url).pathname,venta=op.includes('--venta');
const APPS={puebla:{nom:'La Puebla a fondo',corto:'La Puebla',des:'Carreras en 3D por las calles de La Puebla del Río.',red:'pueblaafondo',guarda:'puebla-',mapas:['puebla'],
  /* lo que solo usa el otro mapa */fuera:['datos/mapa.json','datos/suelo.bin','datos/atajos.json'],
  html:[['<h3>Sales desde</h3>','<h3>Circuito</h3>'],[/ Relieve del camino a Nerva: <a [^>]*>Mapzen Terrain Tiles<\/a>\./,'']]}};
const A=APPS[id];if(!A||!dest)throw Error('Uso: node fuente/aplica.mjs '+Object.keys(APPS).join('|')+' <carpeta> [--venta]');
const lee=f=>fs.readFileSync(O+f,'utf8'),pon=(f,s)=>{const p=path.join(dest,f);fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,s)};
const cambia=(s,a,b,q)=>{if(typeof a=='string'?!s.includes(a):!a.test(s))throw Error('No encuentro en '+q+': '+a);return s.replaceAll?typeof a=='string'?s.replaceAll(a,b):s.replace(a,b):s};
const sw=lee('sw.js'),F=[...sw.match(/F=\[(.*?)\];/s)[1].matchAll(/'([^']*)'/g)].map(m=>m[1]),v=sw.match(/C='nerva-(\d+)'/)[1];
const lista=F.filter(f=>!A.fuera.includes(f.split('?')[0]));
fs.rmSync(dest,{recursive:true,force:true});
for(const f of[...lista.map(f=>f.split('?')[0]),'LICENCIAS.md'])if(f!='./'){const p=path.join(dest,f);fs.mkdirSync(path.dirname(p),{recursive:true});fs.copyFileSync(O+f,p)}
pon('sw.js',cambia(cambia(sw.replace(/F=\[.*?\];/s,()=>'F='+JSON.stringify(lista).replaceAll('"',"'")+';'),"C='nerva-"+v+"'","C='"+A.guarda+v+"'",'sw.js'),"startsWith('nerva-')","startsWith('"+A.guarda+"')",'sw.js'));
let h=lee('index.html');h=cambia(h,'<title>Carrera a Nerva</title>','<title>'+A.nom+'</title>','index.html');h=cambia(h,/<meta name="description" content="[^"]*">/,'<meta name="description" content="'+A.des+'">','index.html');for(const[a,b]of A.html)h=cambia(h,a,b,'index.html');pon('index.html',h);
const m=JSON.parse(lee('manifest.json'));pon('manifest.json',JSON.stringify({...m,id:'/'+id+'/',name:A.nom,short_name:A.corto,description:A.des}));
pon('js/edicion.js','// Montado por fuente/aplica.mjs: no tocar aquí.\nexport const VENTA='+(venta?1:0)+';\nexport const APP='+JSON.stringify({id,mapas:A.mapas,nom:A.nom,red:A.red})+",GUARDA='"+A.guarda+"';\n");
const tam=d=>fs.readdirSync(d,{withFileTypes:true}).reduce((s,e)=>s+(e.isDirectory()?tam(path.join(d,e.name)):fs.statSync(path.join(d,e.name)).size),0);
console.log(A.nom,'· versión',v,'·',lista.length,'archivos ·',(tam(dest)/1e6).toFixed(1),'MB');
