// Hoja de controles: cuatro preguntas independientes (con qué mano se derrapa, con qué se gira, con qué se acelera y cuánto gira) y un dibujo que enseña el resultado. Cualquier combinación vale.
const $=s=>document.querySelector(s);
/** Sensibilidad. R: píxeles hasta el tope del volante; FU: radio del aro, donde empieza el derrape con la izquierda; ti: grados de inclinación; te: rapidez de las flechas. */
export const SEN=[{R:72,FU:90,ti:31,te:4.8},{R:58,FU:76,ti:24,te:6.5},{R:46,FU:64,ti:18,te:9}];
/** Píxeles que hay que llevar el pulgar derecho a la izquierda para derrapar. */
export const DER=32;
export const clave=a=>[a.der,a.man,a.ped].join('-');
const IZQ={arrastre:'saca el pulgar del aro',libre:'saca el pulgar del aro',flechas:'toca dos veces la flecha y mantén',inclina:'inclina de más'};
const DE={pulgar:'desliza el pulgar a la izquierda',botones:'mantén el botón de derrape'};
const may=t=>t[0].toUpperCase()+t.slice(1);
/** Cómo se derrapa con lo elegido: título y frase. */
export const derrape=a=>['Para derrapar',may((a.der=='der'?DE[a.ped]:IZQ[a.man])||IZQ.arrastre)+', girando y sin soltar el gas'];
export function aplica(a){const b=document.body.dataset;b.man=a.man;b.ped=a.ped;b.der=a.der;const t=(SEN[a.sen]||SEN[1]).FU*181/76;const r=$('#aro');r.style.width=r.style.height=t+'px';r.style.margin=`${-t/2}px 0 0 ${-t/2}px`}
// ---------- Dibujo ----------
const AZ='#1d4c9c',RO='#c8231c',AL='#e0a11b',VE='#2f8a4f',CO='#10203f';
const fle=(x,y,g,c,l=20)=>`<g transform="translate(${x} ${y}) rotate(${g})" fill="${c}"><path d="M0 ${-l}l9 12h-5V0h-8v${-l+12}h-5z"/></g>`;
const tx=(x,y,t,c=CO,an='middle',s=13)=>`<text x="${x}" y="${y}" text-anchor="${an}" fill="${c}" font-size="${s}" font-weight="900">${t}</text>`;
function izquierda(a){const d=a.der!='der';if(a.man=='flechas')return`<g fill="${AZ}"><rect x="26" y="74" width="46" height="46"/><rect x="80" y="74" width="46" height="46"/></g><path d="M56 84 42 97l14 13zM96 84l14 13-14 13z" fill="#fff"/>`+(d?tx(76,64,'Dos toques: derrapa',RO):tx(76,64,'Gira',AZ));
  if(a.man=='inclina')return`<g transform="rotate(-14 76 92)"><rect x="40" y="72" width="72" height="40" fill="none" stroke="${AZ}" stroke-width="6"/></g>${fle(28,84,-60,AZ)}${fle(124,84,60,AZ)}`+(d?tx(76,52,'Más inclinado: derrapa',RO):tx(76,52,'Gira',AZ));
  return`<circle cx="76" cy="92" r="30" fill="#fff" stroke="${d?AL:AZ}" stroke-width="7"/><path d="M48 90h20a8 8 0 0 1 16 0h20M76 98v22" fill="none" stroke="${AZ}" stroke-width="6"/><circle cx="76" cy="92" r="7" fill="${AZ}"/>`+(d?fle(40,92,-90,RO,26)+fle(112,92,90,RO,26)+tx(80,50,'Fuera del aro: derrapa',RO,'middle',12):tx(76,50,'Gira',AZ))}
function derecha(a){const d=a.der=='der';if(a.ped=='botones')return`<rect x="292" y="62" width="34" height="58" fill="${VE}"/><rect x="250" y="84" width="36" height="36" fill="#4a5158"/>${d?`<rect x="250" y="56" width="36" height="24" fill="${RO}"/>`:''}`+tx(309,54,'Gas',VE)+tx(244,107,'Freno','#4a5158','end')+(d?tx(244,73,'Derrapa',RO,'end'):'');
  return`<circle cx="288" cy="88" r="20" fill="${VE}"/>${tx(288,93,'Gas','#fff')}${fle(288,64,0,AZ,18)}${fle(288,112,180,'#4a5158',18)}${d?fle(264,88,-90,RO,20):''}`+tx(302,56,'Lanza',AZ,'start')+tx(302,126,'Frena','#4a5158','start')+(d?tx(240,92,'Derrapa',RO,'end'):'')}
const ETI={izq:a=>may(IZQ[a.man]||IZQ.arrastre),der:a=>may(DE[a.ped])};
export function pinta(a){const e=$('#esquema');e.innerHTML=`<svg viewBox="0 0 364 148" role="img" aria-label="${derrape(a).join(': ')}"><rect x="4" y="4" width="356" height="140" rx="16" fill="#e9eefb" stroke="${CO}" stroke-width="6"/><path d="M182 140V112M182 100V72" stroke="#b9c4dd" stroke-width="3"/>${izquierda(a)}${derecha(a)}${tx(76,27,'Mano izquierda','#46577f','middle',12)}${tx(284,27,'Mano derecha','#46577f','middle',12)}</svg>`;
  for(const k of['izq','der'])$(`#controles [data-a="der:${k}"] small`).textContent=ETI[k](a)}
