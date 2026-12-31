// Música de portada, de sala y de podio: la sesión «Intertidal», de pmorales, con el reproductor oficial de SoundCloud. No se copia el audio: si no hay red, simplemente no suena.
const PISTA='https://api.soundcloud.com/tracks/1641233517',API='https://w.soundcloud.com/player/api.js';
/** Segundo de la sesión por el que empieza cada momento, y volumen. */
export const MOMENTOS={intro:{s:597,v:46},final:{s:2850,v:72}};
let caja,w=null,listo=false,quiere=null,vol=0,obj=0,mudo=false,gesto=false,t=null,puesto=null,donde=null,lag=.25,uSalto=-99,nSalto=0,uSuena=-99,tToca=0,err=null;const H=()=>performance.now()/1000;
/** f(momento) da el segundo de la sesión que toca ahora mismo en la sala, o null si cada uno va por libre. Así todos los móviles oyen lo mismo a la vez. */
export const ponReloj=f=>{donde=f;nSalto=0};
const toca=q=>donde?.(q)??null;
const salta=(q,l=0)=>{const s=toca(q);uSalto=H();try{w.seekTo((s==null?MOMENTOS[q].s:s+l)*1000)}catch{}};
const sube=()=>{clearInterval(t);t=setInterval(()=>{vol+=Math.sign(obj-vol)*Math.min(4,Math.abs(obj-vol));try{w.setVolume(vol)}catch{}if(vol==obj){clearInterval(t);if(!obj)try{w.pause()}catch{}}},70)};
function aplica(){if(!listo||!w)return;const q=mudo?null:quiere;caja.classList.remove('toca');clearTimeout(tToca);if(!q){obj=0;sube();return}const m=MOMENTOS[q];obj=m.v;try{if(puesto!=q){puesto=q;vol=0;nSalto=0;w.setVolume(0);salta(q,lag)}w.play()}catch{}sube();/* iPhone no deja que la página arranque un reproductor ajeno: entonces se enseña dónde pulsar */tToca=setTimeout(()=>{if(quiere&&!mudo&&H()-uSuena>3)caja.classList.add('toca')},4500)}
/** Compara con lo que debería sonar en la sala y corrige. «lag» aprende lo que tarda este móvil en saltar. */
function ajusta(e){uSuena=H();caja.classList.remove('toca');if(!puesto||mudo||!quiere)return;const s=toca(puesto);if(s==null){err=null;return}err=s-e.currentPosition/1000;if(H()-uSalto<2.5)return;if(Math.abs(err)>(nSalto<5?.15:.4)){if(nSalto&&Math.abs(err)<2)lag=Math.max(-.5,Math.min(2.5,lag+err*.8));nSalto++;salta(puesto,lag)}}
/** Hay que llamarla desde un toque: los navegadores no dejan sonar nada antes. */
export function despierta(){if(gesto){if(quiere&&!mudo&&H()-uSuena>3)aplica();return}gesto=true;caja=document.querySelector('#musica');if(!caja)return;const f=document.createElement('iframe');f.allow='autoplay; encrypted-media';f.title='Intertidal, de pmorales, en SoundCloud';f.src='https://w.soundcloud.com/player/?url='+encodeURIComponent(PISTA)+'&auto_play=false&hide_related=true&show_comments=false&show_user=true&show_reposts=false&show_teaser=false&show_artwork=false&visual=false&buying=false&sharing=false&download=false&color=%23e0a11b';caja.append(f);
  const s=document.createElement('script');s.src=API;s.onload=()=>{try{w=window.SC.Widget(f);const E=window.SC.Widget.Events;w.bind(E.READY,()=>{listo=true;caja.classList.add('hay');aplica()});let ini=false;w.bind(E.PLAY_PROGRESS,ajusta);w.bind(E.PLAY,()=>{/* el salto al minuto elegido solo vale con la pista ya cargada */if(!ini){ini=true;if(puesto)setTimeout(()=>salta(puesto,lag),120)}})}catch{}};s.onerror=()=>f.remove();document.head.append(s)}
/** q: 'intro', 'final' o null para que se apague poco a poco. */
export function pon(q){if(q===quiere&&puesto)return;quiere=q;if(q&&q!=puesto)puesto=null;aplica()}
export const ponMudo=v=>{if(mudo==!!v)return;mudo=!!v;if(gesto)aplica()};
/** Para las pruebas y para «Probar sonido». */
export const estado=()=>({gesto,listo,quiere,puesto,vol,obj,err,lag,nSalto,suena:H()-uSuena<3});
