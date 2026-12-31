// Música de portada y de podio: la sesión «Intertidal», de pmorales, con el reproductor oficial de SoundCloud. No se copia el audio: si no hay red, simplemente no suena.
const PISTA='https://api.soundcloud.com/tracks/1641233517',API='https://w.soundcloud.com/player/api.js';
/** Segundo de la sesión por el que empieza cada momento, y volumen. */
export const MOMENTOS={intro:{s:597,v:46},final:{s:2850,v:72}};
let caja,w=null,listo=false,quiere=null,vol=0,obj=0,mudo=false,gesto=false,t=null,puesto=null;
const sube=()=>{clearInterval(t);t=setInterval(()=>{vol+=Math.sign(obj-vol)*Math.min(4,Math.abs(obj-vol));try{w.setVolume(vol)}catch{}if(vol==obj){clearInterval(t);if(!obj)try{w.pause()}catch{}}},70)};
function aplica(){if(!listo||!w)return;const q=mudo?null:quiere;if(!q){obj=0;sube();return}const m=MOMENTOS[q];obj=m.v;try{if(puesto!=q){puesto=q;vol=0;w.setVolume(0);w.seekTo(m.s*1000)}w.play()}catch{}sube()}
/** Hay que llamarla desde un toque: los navegadores no dejan sonar nada antes. */
export function despierta(){if(gesto){aplica();return}gesto=true;caja=document.querySelector('#musica');if(!caja)return;const f=document.createElement('iframe');f.allow='autoplay; encrypted-media';f.title='Intertidal, de pmorales, en SoundCloud';f.src='https://w.soundcloud.com/player/?url='+encodeURIComponent(PISTA)+'&auto_play=false&hide_related=true&show_comments=false&show_user=true&show_reposts=false&show_teaser=false&show_artwork=false&visual=false&buying=false&sharing=false&download=false&color=%23e0a11b';caja.append(f);
  const s=document.createElement('script');s.src=API;s.onload=()=>{try{w=window.SC.Widget(f);const E=window.SC.Widget.Events;w.bind(E.READY,()=>{listo=true;caja.classList.add('hay');aplica()});let ini=false;w.bind(E.PLAY,()=>{/* el salto al minuto elegido solo vale con la pista ya cargada */if(!ini){ini=true;const m=MOMENTOS[puesto];if(m)setTimeout(()=>{try{w.seekTo(m.s*1000)}catch{}},120)}})}catch{}};s.onerror=()=>f.remove();document.head.append(s)}
/** q: 'intro', 'final' o null para que se apague poco a poco. */
export function pon(q){if(q===quiere&&puesto)return;quiere=q;if(q&&q!=puesto)puesto=null;aplica()}
export const ponMudo=v=>{mudo=!!v;if(gesto)aplica()};
/** Para las pruebas. */
export const estado=()=>({gesto,listo,quiere,puesto,vol,obj});
