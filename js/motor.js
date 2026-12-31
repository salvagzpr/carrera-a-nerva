// Voz de cada motor, calculada muestra a muestra en el hilo de sonido. No es una grabación: es un modelo sencillo de lo que suena en un coche.
// Cada cilindro explota cuando le toca y nunca dos veces igual; el gas recorre un tubo de escape con eco y silenciador; el diésel añade el golpeteo de la combustión en el bloque, y la admisión, el soplido.
/** cil: cilindros. die: diésel. gol: golpeteo. esc: metros de escape. sil: corte del silenciador en Hz. caj: resonancia de la carrocería en Hz. des: desigualdad entre cilindros. adm: soplido de admisión. tur: turbo. */
export const VOZ={'Peugeot 406':{cil:4,die:1,gol:.62,esc:3.4,sil:520,caj:118,des:.10,adm:.16,tur:.6},'Peugeot 208':{cil:3,die:0,gol:.05,esc:2.7,sil:760,caj:165,des:.20,adm:.34,tur:0},'Peugeot Expert':{cil:4,die:0,gol:.06,esc:3.1,sil:640,caj:128,des:.13,adm:.40,tur:0},'Citroën Berlingo':{cil:4,die:1,gol:.95,esc:3.0,sil:600,caj:150,des:.16,adm:.28,tur:0},'Volkswagen Caddy':{cil:4,die:1,gol:1.25,esc:3.6,sil:470,caj:104,des:.14,adm:.2,tur:1}};
const tam=n=>{let k=1;while(k<n)k*=2;return k};
export class Voz{
  constructor(v,sr){this.v=v;this.sr=sr;this.ph=0;this.rpm=850;this.ca=0;this.bo=0;this.am=[];this.of=[];this.ult=[];this.s=1234567;for(let i=0;i<v.cil;i++){this.am.push(1);this.of.push((this.azar()-.5)*.012);this.ult.push(1)}
    this.fi=Array.from({length:v.cil},(_,i)=>1+v.des*Math.sin(i*2.4+.7));this.n1=tam(sr*.05);this.d1=new Float32Array(this.n1);this.d2=new Float32Array(this.n1);this.i=0;this.L1=2*v.esc/480*sr;this.L2=2*.72/520*sr;this.a1=this.a2=this.l1=this.l2=this.l3=this.dc=this.dx=0;this.ka=0;this.lp=this.hp=0;this.kr=sr/(6.28318*150);this.kh=1-Math.exp(-6.28318*70/sr);this.no=0;this.ad=0;this.tf=0;
    // modos del bloque (golpeteo) y de la carrocería (retumbe): filtros resonantes de dos polos
    const modo=(f,t,g)=>{const r=Math.exp(-1/(t*sr));return{a:2*r*Math.cos(6.28318*f/sr),b:-r*r,g:g*(1-r)*2*Math.sin(6.28318*f/sr),y:0,z:0}};
    this.bl=(v.die?[[620,.0042,.8],[1180,.0034,1],[1930,.0026,.9],[2870,.0019,.6]]:[[900,.003,.5],[2100,.002,.5],[3300,.0014,.4]]).map(m=>modo(m[0]*(1+.12*(v.gol-.7)),m[1],m[2]));this.cj=[modo(v.caj,.010,1),modo(v.caj*2.3,.007,.8)]}
  azar(){this.s=(this.s*1103515245+12345)&0x7fffffff;return this.s/0x7fffffff}
  /** rpm, carga (0 a 1), turbo (0 a 1). */
  llena(o,rpm,carga,turbo){const v=this.v,sr=this.sr,N=v.cil,M=this.n1-1,q=1/(sr*.03),lee=(d,L)=>{const p=this.i-L,k=Math.floor(p),f=p-k;return d[k&M]*(1-f)+d[(k+1)&M]*f};
    for(let n=0;n<o.length;n++){this.rpm+=(rpm-this.rpm)*q;this.ca+=(carga-this.ca)*q;this.bo+=(turbo-this.bo)*q*.3;const c=this.ca,R=this.rpm;this.ph+=R/120/sr;if(this.ph>=1)this.ph-=1;const w=this.azar()*2-1;let p=0,va=0;
      for(let k=0;k<N;k++){let x=this.ph-k/N-this.of[k];x-=Math.floor(x);
        if(x<this.ult[k]){/* explosión: fuerza distinta cada vez, más irregular al ralentí */const ir=R<1100?.16:.07;this.am[k]=this.fi[k]*(1+(this.azar()-.5)*2*ir);this.ka+=this.am[k]*(v.die?1.15-.45*c:.5+.5*c);}
        this.ult[k]=x;const u=x-.27;/* se abre la válvula de escape */if(u>0&&u<.33)p+=this.am[k]*((1-Math.exp(-u*260))*(Math.exp(-u*(40-12*c))*1.5+Math.exp(-u*11)*.42)*Math.cos(u*4.7));const z=x-.55;if(z>0&&z<.27)va+=Math.sin(z*11.6)}
      p*=.30+.70*c;p+=w*p*.10;
      // escape: colector corto y tubo largo, con eco invertido y pérdida de agudos en cada vuelta
      const e2=lee(this.d2,this.L2);this.a2+=(e2-this.a2)*.55;const c1=p-this.a2*.34;this.d2[this.i&M]=c1;const e1=lee(this.d1,this.L1);this.a1+=(e1-this.a1)*.34;const c2=c1-this.a1*.36;this.d1[this.i&M]=c2;this.i++;
      const fc=1-Math.exp(-6.28318*(v.sil*(1+1.5*c)+R*.09)/sr);this.l1+=(c2-this.l1)*fc;this.l2+=(this.l1-this.l2)*fc;/* la boca del escape radia la variación del flujo, no el flujo: por eso se oyen los armónicos y no solo el zumbido grave */const ra=(this.l2-this.lp)*this.kr;this.lp=this.l2;this.l3+=(ra-this.l3)*.42;let y=this.l3;this.hp+=(y-this.hp)*this.kh;y-=this.hp*.8;
      // golpeteo: ráfaga muy corta que hace sonar el bloque
      const g=this.ka*v.gol*(w*.8+.2);this.ka*=1-1/(sr*.0011);let b=0;for(const m of this.bl){const t=g*m.g*60+m.a*m.y+m.b*m.z;m.z=m.y;m.y=t;b+=t}
      let r=0;for(const m of this.cj){const t=y*m.g+m.a*m.y+m.b*m.z;m.z=m.y;m.y=t;r+=t}
      this.no+=(w-this.no)*(.05+.10*R/6000);this.ad+=(this.no-this.ad)*.02;const ai=(this.no-this.ad)*va*v.adm*(.12+.9*c)*(.35+R/4500);
      this.tf+=(2200+this.bo*5200)/sr;if(this.tf>1)this.tf-=1;const tu=v.tur?Math.sin(this.tf*6.28318)*.012*v.tur*this.bo*this.bo+(this.no-this.ad)*.05*v.tur*this.bo:0;
      let s=y*1.25+r*.9+b*.6+ai*1.6+tu;this.dc+=(s-this.dc)*.0016;s-=this.dc;s*=(.74+.42*c)*Math.sqrt(2200/(R+700))*(v.vol||1);o[n]=s/(1+Math.abs(s)*.5)}if(!(Math.abs(o[o.length-1])<9)){/* un cálculo estropeado dejaría mudo todo el juego: se empieza de nuevo */o.fill(0);for(const k of['a1','a2','l1','l2','l3','dc','dx','ka','lp','hp','no','ad','tf','ph','ca','bo'])this[k]=0;this.rpm=900;this.d1.fill(0);this.d2.fill(0);for(const m of[...this.bl,...this.cj])m.y=m.z=0}}}
if(typeof registerProcessor!='undefined')registerProcessor('motor',class extends AudioWorkletProcessor{
  static get parameterDescriptors(){return['rpm','carga','turbo'].map((name,i)=>({name,defaultValue:i?0:850,automationRate:'k-rate'}))}
  constructor(o){super();this.m=new Voz(o.processorOptions,sampleRate);this.vivo=true;this.port.onmessage=()=>this.vivo=false}
  process(e,s,p){this.m.llena(s[0][0],p.rpm[0],p.carga[0],p.turbo[0]);return this.vivo}});
