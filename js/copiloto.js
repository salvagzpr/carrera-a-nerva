// El guasón de a bordo: no canta giros ni curvas (cansaba); solo suelta la suya cuando pasa algo. Usa la voz en español que ya trae el teléfono; no se descarga ni se imita ninguna grabación.
let on=true,mudo=false,voz=null,ult=-99,uPrio=0;const S=typeof speechSynthesis=='undefined'?null:speechSynthesis;
const busca=()=>{const l=S?.getVoices?.()||[],es=l.filter(v=>v.lang.replace('_','-')=='es-ES');voz=es.find(v=>v.localService&&/jorge|diego|pablo|male|hombre/i.test(v.name))||es.find(v=>v.localService)||es[0]||l.find(v=>/^es/i.test(v.lang))||null};if(S){busca();try{S.addEventListener('voiceschanged',busca)}catch{}}
export const hay=()=>!!S&&!!voz;
export const pon=(si,m)=>{on=si;mudo=m;if(!on||mudo)S?.cancel()};
/** En iPhone la voz solo se activa dentro de una pulsación. */
export const despierta=()=>{if(!S||despierta.ya)return;despierta.ya=1;try{const u=new SpeechSynthesisUtterance(' ');u.volume=0;S.speak(u)}catch{}};
/** prio: 0 comentario, 1 golpe, 2 gordo, 3 urgente. Lo urgente corta a lo demás; un comentario no pisa nada. */
export function habla(t,prio=0){if(!on||mudo||!hay()||document.hidden)return false;const h=performance.now()/1000,ocupado=S.speaking&&h-ult<4;if(ocupado&&prio<=uPrio)return false;if(h-ult<[7,4.5,2,0][prio])return false;try{if(S.speaking||S.pending)S.cancel();const u=new SpeechSynthesisUtterance(t);u.voice=voz;u.lang=voz.lang;u.rate=1.08+Math.random()*.2;u.pitch=.85+Math.random()*.4;u.volume=1;S.speak(u);ult=h;uPrio=prio;habla.dicho=t;return true}catch{return false}}
/** Frases por situación. Se barajan: no se repite ninguna hasta que han salido todas. */
const G={
  roce:['¡Uy, uy, uy!','¡Jesús!','¡La pintura, criatura!','Eso con un trapito se va.','¡Arrímate más, si puedes!','¡Quieto parado!','Eso ya venía así.'],
  golpe:['¡Cincuenta sacos, Jesús!','¡Jesús, qué porrazo!','¡Ay, ay, ay! ¡Cincuenta sacos de chapa!','¡Pero a dónde vas, alma de cántaro!','¡Me ha temblado hasta el carné!','¡El parachoques, que se queda ahí!','¡Jesús, Jesús, Jesús!','¡Eso lo arregla mi primo en dos patadas!','¡Vaya mamporro, compadre!','¡Que venga el perito, y que traiga silla!','¡Se me ha caído el bocadillo!','¡Que la pared estaba antes que tú!'],
  muerte:['¡Cincuenta sacos! ¡Cincuenta sacos tirados al barranco!','¡Ay, mi madre, el coche!','¡Jesús! ¡Siniestro total, y sin merendar!','¡Llama al seguro, que yo no me atrevo!','¡Esto ya no lo quieren ni para piezas!'],
  trafico:['¡Que ese señor iba a comprar el pan!','¡Los papeles, que hay que dar parte!','¡Jesús, que llevaba preferencia!','¡Al hombre no, hombre, al hombre no!'],
  trompo:['¡Una vuelta más y nos dan la oreja!','¡Que me mareo, Jesús!','¡Para, para, que he comido!','¡Olé los trompos buenos!'],
  salto:['¡Que volamos, Jesús!','¡Ni el cohete de la feria!','¡Las muelas! ¡Que se me caen las muelas!'],
  roza:['¡Ahí no cabía ni un papel!','¡Me he visto en el telediario!','¡Pero qué arte tienes!'],
  derrape:['¡De lado, como los cangrejos!','¡Olé, qué arte!','¡Las gomas, que cuestan un dinero!'],
  poli:['¡La Guardia Civil! ¡Tú, como si nada!','¡Ojo, control en la Venta! ¡Pon cara de bueno!'],
  huida:['Los hemos perdido. ¡Qué arte, Jesús!'],multa:['¡Cincuenta sacos de multa, Jesús!','Multazo. Hoy pagas tú.'],
  reserva:['Vamos con los vapores. Para a echar gasolina.'],seco:['Tirados. A empujar, campeón.'],lavado:['Lleno y lavadito. Como nuevo.'],
  agua:['¡Al agua, patos!','¡Jesús, que no sé nadar!'],aceite:['¡Aceite! ¡Y del bueno!'],albero:['¡No veo un pimiento!'],
  salida:['¡Maricón el último!'],nerva:['¡Nerva! ¡Ponme una fresquita, Jesús!','¡Hemos llegado! ¡Y enteros, casi!']};
const PR={roce:0,golpe:1,trafico:1,trompo:1,salto:0,roza:0,derrape:0,huida:1,multa:1,reserva:2,lavado:0,aceite:1,albero:1,poli:3,agua:3,muerte:3,seco:3,salida:3,nerva:3},saco={};
/** Suelta una frase de esa situación. */
export function suelta(k){if(!G[k])return false;let l=saco[k];if(!l?.length)l=saco[k]=G[k].map(t=>[Math.random(),t]).sort((a,b)=>a[0]-b[0]).map(q=>q[1]);if(habla(l.at(-1),PR[k])){l.pop();return true}return false}
const AV={'¡Control de la Venta!':'poli','Los has despistado':'huida','¡Multa!':'multa','En reserva':'reserva','Sin gasolina':'seco','Chapa y lavado':'lavado','¡Al agua!':'agua','¡Aceite!':'aceite','¡Albero!':'albero','¡NERVA!':'nerva'};
/** Comenta un aviso del juego, si tiene frase. */
export const dice=t=>{if(AV[t])suelta(AV[t])};
