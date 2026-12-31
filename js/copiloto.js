// Copiloto: lee en voz alta los giros, las curvas y lo que pasa. Usa la voz en español que ya trae el teléfono; no se descarga nada.
let on=true,mudo=false,voz=null,ult=0,uPrio=0,uGiro=null,uCurva=-9;const S=typeof speechSynthesis=='undefined'?null:speechSynthesis;
const busca=()=>{const l=S?.getVoices?.()||[];voz=l.find(v=>v.lang=='es-ES'&&v.localService)||l.find(v=>v.lang=='es-ES')||l.find(v=>/^es/i.test(v.lang))||null};if(S){busca();try{S.addEventListener('voiceschanged',busca)}catch{}}
export const hay=()=>!!S&&!!voz;
export const pon=(si,m)=>{on=si;mudo=m;if(!on||mudo)S?.cancel()};
/** En iPhone la voz solo se activa dentro de una pulsación. */
export const despierta=()=>{if(!S||despierta.ya)return;despierta.ya=1;try{const u=new SpeechSynthesisUtterance(' ');u.volume=0;S.speak(u)}catch{}};
/** prio: 0 comentario, 1 curva, 2 giro, 3 urgente. Lo urgente corta a lo demás; un comentario no pisa nada. */
export function habla(t,prio=0){if(!on||mudo||!hay()||document.hidden)return false;const h=performance.now()/1000,ocupado=S.speaking&&h-ult<4;if(ocupado&&prio<=uPrio)return false;if(prio==0&&h-ult<5)return false;try{if(S.speaking||S.pending)S.cancel();const u=new SpeechSynthesisUtterance(t);u.voice=voz;u.lang=voz.lang;u.rate=prio>1?1.18:1.1;u.pitch=1;u.volume=1;S.speak(u);ult=h;uPrio=prio;habla.dicho=t;return true}catch{return false}}
const al=l=>l[Math.random()*l.length|0];
const DICE={'¡Control de la Venta!':[['¡La Guardia Civil! ¡Písale, o para!','¡Ojo, control en la Venta!'],3],'Los has despistado':[['Los hemos perdido. ¡Qué arte!'],1],'¡Multa!':[['Multazo. Hoy pagas tú.'],1],'En reserva':[['Vamos en reserva, para en la próxima gasolinera.'],2],'Sin gasolina':[['Nos hemos quedado tirados, sin gasolina.'],3],'Chapa y lavado':[['Lleno y lavadito.'],0],'¡Al agua!':[['¡Al agua, patos!'],3],'¡Aceite!':[['¡Aceite!'],2],'¡Albero!':[['¡No se ve nada!'],1],'¡Siniestro!':[['¡Que nos matamos!','¡Ay, mi madre, el coche!'],3],'¡NERVA!':[['¡Nerva! ¡Hemos llegado!'],3],'¡Arsa!':[['¡Vámonos, a Nerva!','¡Venga, tira millas!'],3]};
/** Comenta un aviso del juego, si tiene frase. */
export const dice=t=>{const d=DICE[t];if(d)habla(al(d[0]),d[1])};
const lado=g=>g>0?'a la izquierda':'a la derecha';
/** Próximo cruce: m = {g giro, l metros, c camino}. Lo avisa de lejos y otra vez encima. v en m/s. */
export function giro(m,v){if(!m){uGiro=null;return}if(m.g>3.1){if(uGiro!='vuelta'){uGiro='vuelta';habla('Vamos al revés, da la vuelta.',2)}return}const k=(m.c?.id??0)+lado(m.g);if(uGiro?.k!=k)uGiro={k,n:0};const s=m.l/Math.max(7,v);
  if(uGiro.n<2&&(s<1.9||m.l<26)){uGiro.n=2;habla(`Ahora, ${lado(m.g)}.`,2)}else if(uGiro.n<1&&s<6.5&&s>3){uGiro.n=1;const d=Math.max(50,Math.round(m.l/50)*50),r=m.c?.anillo?'en la glorieta, ':'';habla(`En ${d} metros, ${r}${lado(m.g)}.`,2)}}
/** Curvas que vienen, como un copiloto de rally. r: puntos de la ruta; v en m/s; giro: hay cruce cerca. */
export function curva(r,v,cruce){const h=performance.now()/1000;if(h-uCurva<4.5||v<13||r.length<4)return;const d0=v*1.6,d1=v*3.6;let L=0,p=null,gi=0,en=null;for(let i=1;i<r.length;i++){const dx=r[i][0]-r[i-1][0],dz=r[i][1]-r[i-1][1],l=Math.hypot(dx,dz);if(l<.5)continue;const a=Math.atan2(dx,dz);if(p!=null&&L>d0*.8&&L<d1+45){const g=Math.atan2(Math.sin(a-p),Math.cos(a-p));if(Math.sign(g)==Math.sign(gi)||Math.abs(gi)<.06)gi+=g;else if(Math.abs(gi)<.5)gi=g;if(en==null&&Math.abs(gi)>.2)en=L}p=a;L+=l;if(L>d1+45)break}
  if(en==null||en>d1||Math.abs(gi)<.6||cruce!=null&&Math.abs(cruce-en)<60)return;uCurva=h;habla(Math.abs(gi)>1.9?`Horquilla ${lado(gi)}`:Math.abs(gi)>1.05?`Curva cerrada ${lado(gi)}`:`Curva ${lado(gi)}`,1)}
