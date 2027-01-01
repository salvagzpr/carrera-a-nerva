// Junta fuente/calles/*.txt en js/casas-puebla.js. Uso: node fuente/calles.mjs
import fs from 'fs';const D=new URL('./calles/',import.meta.url).pathname,l=[];for(const f of fs.readdirSync(D).sort())for(const s of fs.readFileSync(D+f,'utf8').split('\n')){const t=s.trim();if(!t||t[0]=='#')continue;const n=t.split('|').length;if(n<7||n>8)throw Error(f+': '+t);l.push(t)}
const k=new Set();for(const t of l){const q=t.split('|')[0];if(k.has(q))console.log('repetida',q);k.add(q)}
fs.writeFileSync(new URL('../js/casas-puebla.js',import.meta.url).pathname,'// Generado por fuente/calles.mjs a partir de fuente/calles/*.txt. Una línea por casa: qué hay en la fachada, sin números de portal ni nada que señale quién vive.\nexport const CASAS=`'+l.join('\n')+'`;\n');console.log(l.length,'casas')
