// Junta las casas descritas en js/casas-puebla.js. Uso: node fuente/calles.mjs [--catastro]
// fuente/calles/*.txt: a mano, mandan. fuente/catastro/*.txt: leídas en las fotos de fachada del Catastro. Con --catastro, solo estas: es lo que lleva la aplicación de venta.
import fs from 'fs';
const solo=process.argv.includes('--catastro'),R=new URL('./',import.meta.url).pathname;
const lee=(D,l=[])=>{if(fs.existsSync(D))for(const f of fs.readdirSync(D).sort())for(const s of fs.readFileSync(D+f,'utf8').split('\n')){const t=s.trim();if(!t||t[0]=='#')continue;const n=t.split('|').length;if(n<7||n>8)throw Error(f+': '+t);l.push(t)}return l};
const clave=t=>t.split('|')[0],mano=solo?[]:lee(R+'calles/'),foto=lee(R+'catastro/'),k=new Set();for(const t of mano){const q=clave(t);if(k.has(q))console.log('repetida',q);k.add(q)}
/* la misma casa puede venir con un metro de diferencia */const cerca=t=>{const[x,z]=clave(t).split(',').map(Number);for(let i=-2;i<3;i++)for(let j=-2;j<3;j++)if(k.has((x+i)+','+(z+j)))return true;return false};
const l=[...foto.filter(t=>!cerca(t)),...mano];
fs.writeFileSync(R+'../js/casas-puebla.js','// Generado por fuente/calles.mjs. Una línea por casa: qué hay en la fachada, sin números de portal ni nada que señale quién vive.\nexport const CASAS=`'+l.join('\n')+'`;\n');console.log(l.length,'casas:',mano.length,'a mano y',l.length-mano.length,'con las fotos del Catastro')
