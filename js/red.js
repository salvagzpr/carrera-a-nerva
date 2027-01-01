// Partida en línea sin servidor propio. Los móviles se encuentran en dos intermediarios MQTT públicos y gratuitos y, si pueden, pasan a hablarse directamente (WebRTC).
// Por la red solo viajan el coche elegido y la posición en el juego. Lo que llega se trata como no fiable: se comprueba antes de usarlo.
import {APP} from './edicion.js';
const BR=window.__BROKERS||['wss://broker.emqx.io:8084/mqtt','wss://broker.hivemq.com:8884/mqtt'];const ENC=new TextEncoder(),DEC=new TextDecoder();
const cad=s=>{const b=ENC.encode(s);return[b.length>>8,b.length&255,...b]};
const paq=(t,c)=>{const l=[];let n=c.length;do{let d=n%128;n=n>>7;if(n)d|=128;l.push(d)}while(n);const u=new Uint8Array(1+l.length+c.length);u[0]=t;u.set(l,1);u.set(c,1+l.length);return u};
export class Mqtt{constructor(url,tema,oye,cambia){Object.assign(this,{url,tema,oye,cambia,ok:false,fin:false,esp:800});this.abre()}
  abre(){if(this.fin)return;let w;try{w=this.w=new WebSocket(this.url,'mqtt')}catch{return this.otra()}w.binaryType='arraybuffer';const guard=setTimeout(()=>{if(!this.ok)try{w.close()}catch{}},9000);
    w.onopen=()=>w.send(paq(0x10,[...cad('MQTT'),4,2,0,25,...cad('nerva_'+Math.random().toString(36).slice(2,12))]));
    // Un mensaje puede llegar partido en varias tramas, o varios en una: se acumula y se lee solo lo completo
    let r=new Uint8Array(0);w.onmessage=e=>{const x=new Uint8Array(e.data);if(r.length){const j=new Uint8Array(r.length+x.length);j.set(r);j.set(x,r.length);r=j}else r=x;
      for(;;){if(r.length<2)return;let i=1,n=0,m=1,d;do{if(i>=r.length)return;d=r[i++];n+=(d&127)*m;m*=128}while(d&128&&i<6);if(n>200000){w.close();return}if(r.length<i+n)return;const t=r[0]>>4,c=r.subarray(i,i+n);r=r.subarray(i+n);
        if(t==2&&c[1]==0){clearTimeout(guard);w.send(paq(0x82,[0,1,...cad(this.tema+'/#'),0]))}else if(t==9){this.ok=true;this.esp=800;this.cambia()}else if(t==3){const l=c[0]*256+c[1];try{this.oye(DEC.decode(c.subarray(2+l)))}catch(q){console.error(q)}}}};
    w.onclose=()=>{clearTimeout(guard);if(this.w!=w)return;const a=this.ok;this.ok=false;if(a)this.cambia();this.otra()};w.onerror=()=>{};clearInterval(this.pi);this.pi=setInterval(()=>{if(this.ok)try{w.send(new Uint8Array([0xC0,0]))}catch{}},15000)}
  otra(){if(this.fin)return;clearTimeout(this.re);this.re=setTimeout(()=>this.abre(),this.esp);this.esp=Math.min(8000,this.esp*1.7)}
  /** ret: se queda guardado en el intermediario y lo recibe quien llegue después. */
  envia(sub,s,ret){if(!this.ok||this.w.bufferedAmount>60000)return false;try{const b=ENC.encode(s),t=cad(this.tema+'/'+sub);const c=new Uint8Array(t.length+b.length);c.set(t);c.set(b,t.length);this.w.send(paq(ret?0x31:0x30,c));return true}catch{return false}}
  cierra(){this.fin=true;clearInterval(this.pi);clearTimeout(this.re);try{this.w.close()}catch{}}}
export class Sala{
  constructor(cod,yo,oye){this.cod=cod;this.yo=yo;this.oye=oye;this.id=Math.random().toString(36).slice(2,8);this.gente=new Map();this.vis=new Map();this.n=0;this.t0=Date.now();this.rtc=new Map();const tema=APP.red+'/v1/'+cod;this.b=BR.map(u=>new Mqtt(u,tema,s=>this.llega(s),()=>oye('red',this.estado())));this.la=setInterval(()=>this.late(),1500);this.late()}
  estado(){return{ok:this.b.some(b=>b.ok),directos:[...this.rtc.values()].filter(r=>r.dc?.readyState=='open').length}}
  late(){this.manda('hola',this.yo());const h=Date.now();for(const[id,g]of this.gente)if(h-g.vez>14000){this.gente.delete(id);this.corta(id);this.oye('sale',id,g)}else if(h-g.vez<4000&&this.id<id&&!this.rtc.has(id))this.llama(id)}
  /** tipo, datos. rapido: posiciones; se admite perder alguna. */
  manda(tipo,datos,rapido=false){const m=[this.id,(this.n=(this.n+1)%1e9),tipo,datos],s=JSON.stringify(m);if(rapido){let todos=this.gente.size>0;for(const id of this.gente.keys()){const d=this.rtc.get(id)?.dc;if(d?.readyState=='open'){if(d.bufferedAmount<20000)try{d.send(s)}catch{}}else todos=false}/* quien no está en directo la recibe por los dos intermediarios: vale la que llegue antes */if(!todos)for(const b of this.b)b.envia('p',s);return}
    for(const r of this.rtc.values())if(r.dc?.readyState=='open')try{r.dc.send(s)}catch{}for(const b of this.b)b.envia('e',s)}
  /** A uno solo, por el camino más corto. */
  a(id,tipo,datos){const s=JSON.stringify([this.id,(this.n=(this.n+1)%1e9),tipo,datos]),d=this.rtc.get(id)?.dc;if(d?.readyState=='open')try{d.send(s);return}catch{}for(const b of this.b)b.envia('p',s)}
  directo(id){return this.rtc.get(id)?.dc?.readyState=='open'}
  llega(s){if(s.length>9000)return;let m;try{m=JSON.parse(s)}catch{return}if(!Array.isArray(m)||m.length!=4)return;const[id,n,t,d]=m;if(typeof id!='string'||id.length>8||id==this.id||typeof t!='string')return;const k=id+t+n;if(this.vis.has(k))return;this.vis.set(k,1);if(this.vis.size>900){let i=0;for(const q of this.vis.keys()){this.vis.delete(q);if(++i>400)break}}
    if(t=='adios'){const g=this.gente.get(id);if(g){this.gente.delete(id);this.corta(id);this.oye('sale',id,g)}return}
    if(t[0]=='#')return this.senal(id,t,d);let g=this.gente.get(id);if(!g){if(t!='hola'||this.gente.size>=11)return;g={vez:0};this.gente.set(id,g)}g.vez=Date.now();if(t=='hola'){const nuevo=!g.d;g.d=d;this.oye(nuevo?'entra':'hola',id,g);if(nuevo)setTimeout(()=>this.manda('hola',this.yo()),200);return}this.oye(t,id,d)}
  // --- Conexión directa. La inicia quien tiene el identificador menor
  nueva(id){const r={pc:new RTCPeerConnection({iceServers:[{urls:'stun:stun.l.google.com:19302'},{urls:'stun:stun.cloudflare.com:3478'}]}),c:[],t:Date.now()};this.rtc.set(id,r);r.pc.onicecandidate=e=>e.candidate&&this.manda('#c',[id,e.candidate.toJSON()]);r.pc.onconnectionstatechange=()=>{if(/failed|closed/.test(r.pc.connectionState)&&this.rtc.get(id)==r){r.dc=null;setTimeout(()=>{if(this.rtc.get(id)==r){this.corta(id)}},12000)}this.oye('red',this.estado())};r.pc.ondatachannel=e=>this.canal(r,e.channel);return r}
  canal(r,dc){r.dc=dc;dc.onmessage=e=>typeof e.data=='string'&&this.llega(e.data);dc.onopen=dc.onclose=()=>this.oye('red',this.estado())}
  async llama(id){if(!window.RTCPeerConnection)return;try{const r=this.nueva(id);this.canal(r,r.pc.createDataChannel('n',{ordered:false,maxRetransmits:0}));await r.pc.setLocalDescription(await r.pc.createOffer());this.manda('#o',[id,r.pc.localDescription.sdp])}catch{}}
  async senal(id,t,d){if(!window.RTCPeerConnection||!Array.isArray(d)||d[0]!=this.id)return;try{let r=this.rtc.get(id);if(t=='#o'){if(r)this.corta(id);r=this.nueva(id);await r.pc.setRemoteDescription({type:'offer',sdp:String(d[1])});await r.pc.setLocalDescription(await r.pc.createAnswer());this.manda('#a',[id,r.pc.localDescription.sdp])}else if(!r)return;else if(t=='#a')await r.pc.setRemoteDescription({type:'answer',sdp:String(d[1])});else if(t=='#c'){if(!r.pc.remoteDescription){r.c.push(d[1]);return}await r.pc.addIceCandidate(d[1])}for(const c of r.c.splice(0))await r.pc.addIceCandidate(c)}catch{}}
  corta(id){const r=this.rtc.get(id);if(r){this.rtc.delete(id);try{r.pc.close()}catch{}}}
  /** Manda el más antiguo de la sala. */
  jefe(){let m=[this.yo().tele?9.1e15:this.t0,this.id];for(const[id,g]of this.gente){const t=g.d?.tele?9.1e15:+g.d?.t0||9e15;if(t<m[0]||t==m[0]&&id<m[1])m=[t,id]}return m[1]}
  cierra(){this.manda('adios',0);clearInterval(this.la);for(const id of[...this.rtc.keys()])this.corta(id);setTimeout(()=>this.b.forEach(b=>b.cierra()),300)}}
