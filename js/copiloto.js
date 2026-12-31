// El guasón de a bordo: no canta giros ni curvas (cansaba); solo suelta la suya cuando pasa algo. Dos voces: la grabada de un amigo, con su permiso y sin transformar (voces/), y la del teléfono para lo que no está grabado.
import {di,cargaVoces,callaVoz} from './sonido.js';
/** Lo que se oye en cada grabación. */
const D={luz:'Ahorita se fue la luz.',volvio:'Luego volvió.',casa:'Aquí estoy en casa, tranquilo ya. Nítido.',tranquilo:'Está bien, tranquilo.',recojo:'Ya yo voy y te recojo como a las nueve.',munecos:'Sí, estoy mirando a esos muñecos ahora.',manana:'Mañana nos vamos. Nítido, tranquilo.',levantado:'Ya estoy levantado, estoy levantado.',taller:'Estoy arreglándolo ahora.',arreglando:'Estoy arreglándolo ahora.',nopasa:'No pasa nada.',tranquilos:'Estamos tranquilos. Nítido.',nitido:'¡Ey, nítido, nítido, máquina!',maquina:'¡Vamos, máquina, máquina!',estudia:'Trabaja y estudia mucho por ahí. Si Dios quiere, nos vemos.',sidios:'Si Dios quiere, nos vemos.',hermano:'¡Ey, mi hermano, qué chulo está eso! Nítido, heavy.',chulo:'¡Qué chulo está eso! Nítido, heavy.',quiero:'Los quiero mucho a todos.',navidad:'¡Feliz Navidad!',montanas:'¿Dónde son esas montañas?',pinga:'¡Está de pinga eso ahí!',gracias:'Muchas gracias, muchas gracias.',visitan:'Sí, vengan y me visitan.',recibidos:'Son bien recibidos aquí.',heavy:'Nítido, nítido. ¡Heavy!'};
/** Qué grabaciones pegan en cada situación. En los golpes se turna con el cuñado; en lo demás manda la grabación. */
const V={roce:['nopasa','tranquilo','tranquilos'],golpe:['arreglando','nopasa','tranquilo','taller'],muerte:['luz'],vuelve:['volvio','levantado'],trompo:['tranquilos','tranquilo','levantado'],salto:['pinga','chulo'],derrape:['nitido','heavy','chulo','hermano'],roza:['maquina','nitido'],perfecta:['maquina'],adelanta:['sidios','estudia'],grua:['recojo'],seco:['manana'],lavado:['taller','gracias'],pita:['navidad'],sierra:['montanas'],pueblo:['visitan'],nerva:['recibidos'],podio:['munecos','quiero'],caja:['gracias','heavy'],huida:['casa']};
export const carga=()=>cargaVoces(Object.keys(D));
let on=true,mudo=false,voz=null,ult=-99,uPrio=0;const S=typeof speechSynthesis=='undefined'?null:speechSynthesis;
const busca=()=>{const l=S?.getVoices?.()||[],es=l.filter(v=>v.lang.replace('_','-')=='es-ES');voz=es.find(v=>v.localService&&/jorge|diego|pablo|male|hombre/i.test(v.name))||es.find(v=>v.localService)||es[0]||l.find(v=>/^es/i.test(v.lang))||null};if(S){busca();try{S.addEventListener('voiceschanged',busca)}catch{}}
export const hay=()=>!!S&&!!voz;
export const pon=(si,m)=>{on=si;mudo=m;if(!on||mudo){S?.cancel();callaVoz()}};
/** En iPhone la voz solo se activa dentro de una pulsación. */
export const despierta=()=>{if(!S||despierta.ya)return;despierta.ya=1;try{const u=new SpeechSynthesisUtterance(' ');u.volume=0;S.speak(u)}catch{}};
/** prio: 0 comentario, 1 golpe, 2 gordo, 3 urgente. Lo urgente corta a lo demás; un comentario no pisa nada. */
let fVoz=0;const toca=prio=>{if(!on||mudo||document.hidden)return false;const h=performance.now()/1000,ocupado=h<fVoz||S?.speaking&&h-ult<4;return !(ocupado&&prio<=uPrio)&&h-ult>=[7,4.5,2,0][prio]};
/** Suena una grabación de esa situación, si la hay y es momento. Devuelve su texto, o nada. */
function graba(k){const l=V[k],p=PR[k]??0;if(!l||!toca(p))return;let q=saco['v'+k];if(!q?.length)q=saco['v'+k]=[...l].sort(()=>Math.random()-.5);const n=q.at(-1),d=di(n);if(!d)return;q.pop();S?.cancel();ult=performance.now()/1000;fVoz=ult+d;uPrio=p;habla.dicho=D[n];return D[n]}
export function habla(t,prio=0){if(!hay()||!toca(prio))return false;const h=performance.now()/1000;callaVoz();fVoz=0;try{if(S.speaking||S.pending)S.cancel();const u=new SpeechSynthesisUtterance(t);u.voice=voz;u.lang=voz.lang;u.rate=1.08+Math.random()*.2;u.pitch=.85+Math.random()*.4;u.volume=1;S.speak(u);ult=h;uPrio=prio;habla.dicho=t;return true}catch{return false}}
/** Frases por situación. Se barajan: no se repite ninguna hasta que han salido todas. */
const G={
  roce:['Eso te lo arregla mi cuñado.','Un bollito y para adelante.','Eso con un trapito se va. Lo dice mi cuñado.','¡La pintura, criatura!','Mi cuñado tiene un bote de ese color.','Eso ya venía así.','¡Jesús! Eso, ni lo mires.','Mi cuñado, con un cepillo de dientes, te lo deja nuevo.'],
  golpe:['Eso te lo arregla mi cuñado.','Mi cuñado te lo endereza por cincuenta sacos, Jesús.','¡Jesús, qué porrazo! Llámame a mi cuñado.','Masilla y espray. Mi cuñado tiene de los dos.','Mi cuñado tiene una puerta igual en el corral.','Eso mi cuñado lo saca con una ventosa.','Llévaselo a mi cuñado y dile que vas de mi parte.','Mi cuñado dice que así tiene más personalidad.','Mi cuñado te lo hace sin factura.','¡Cincuenta sacos de chapa! Mi cuñado, cuarenta.','Si llama el seguro, que hable mi cuñado.','Mi cuñado se compra la moto contigo.','Eso, dos martillazos de mi cuñado.','¡El parachoques! Guárdalo, que mi cuñado lo pega.'],
  muerte:['¡Esto ya no lo arregla ni mi cuñado!','Mi cuñado dice que no hace milagros.','¡Cincuenta sacos! ¡Cincuenta sacos tirados al barranco!','¡Ay, mi madre, el coche!','¡Jesús! ¡Siniestro total, y sin merendar!','¡Llama al seguro, que yo no me atrevo!','¡Esto ya no lo quieren ni para piezas!'],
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
const PR={roce:0,golpe:1,trafico:1,trompo:1,salto:0,roza:0,derrape:0,huida:1,multa:1,reserva:2,lavado:0,aceite:1,albero:1,poli:3,agua:3,muerte:3,seco:3,salida:3,nerva:3,vuelve:2,perfecta:2,adelanta:0,grua:2,pita:0,sierra:1,pueblo:2,podio:3,caja:0},saco={};
const mira=k=>{let l=saco[k];if(!l?.length)l=saco[k]=G[k].map(t=>[Math.random(),t]).sort((a,b)=>a[0]-b[0]).map(q=>q[1]);return l};
/** Suelta una frase de esa situación. */
export function suelta(k){if(graba(k))return true;if(!G[k])return false;const l=mira(k);if(habla(l.at(-1),PR[k])){l.pop();return true}return false}
/** Igual, pero devuelve la frase para enseñarla en pantalla aunque el móvil no tenga voz o esté callada. */
export function frase(k){frase.n=!frase.n;const g=frase.n&&graba(k);if(g)return g;const t=mira(k).pop();habla(t,PR[k]);return t}
const AV={'¡Control de la Venta!':'poli','Los has despistado':'huida','¡Multa!':'multa','En reserva':'reserva','Sin gasolina':'seco','Chapa y lavado':'lavado','¡Al agua!':'agua','¡Aceite!':'aceite','¡Albero!':'albero','¡NERVA!':'nerva'};
/** Comenta un aviso del juego, si tiene frase. */
export const dice=t=>{if(AV[t])suelta(AV[t])};
