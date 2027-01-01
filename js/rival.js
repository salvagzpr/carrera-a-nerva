// Los demás coches, donde están ahora y no donde estaban. Cada mensaje dice en qué momento exacto se tomó; con la diferencia entre relojes se sabe su edad y se adelanta la posición lo que haga falta. Así dos móviles ven la misma carrera.
const lim=(v,a,b)=>Math.min(b,Math.max(a,v)),giro=a=>Math.atan2(Math.sin(a),Math.cos(a));
/** Diferencia entre el reloj de otro móvil y este, en milisegundos. Se mide con idas y vueltas: vale la más rápida de los últimos 40 segundos, que es la que menos engaña. */
export class Reloj{constructor(){this.m=[];this.d=0;this.v=null}
  mide(t0,suyo,h){const v=h-t0;if(!(v>=0&&v<3000))return;this.m=this.m.filter(q=>h-q[2]<4e4).slice(-23);this.m.push([v,suyo-(t0+h)/2,h]);const b=this.m.reduce((a,q)=>q[0]<a[0]?q:a);this.d=b[1];this.v=b[0]}
  get listo(){return this.m.length>0}}
const AC=.3,TOPE=.6,SUAVE=.09;
/** o: {t, x, z, yaw, X, Z, aX, aZ, w}: momento (en segundos de este móvil), sitio, rumbo, velocidad y aceleración en el mundo y velocidad de giro. */
export class Lejano{constructor(){this.o=null;this.h=0;this.e=[0,0,0]}
  recibe(o,h){if(this.o&&o.t<=this.o.t)return false;const a=this.o&&this.en(h);this.o=o;this.h=h;this.e=[0,0,0];if(a){const b=this.calcula(h),e=[a.x-b.x,a.z-b.z,giro(a.yaw-b.yaw)];/* lo que se había fallado se corrige en una décima, sin salto; si es mucho, es que lo ha movido la grúa */if(Math.hypot(e[0],e[1])<14)this.e=e}return true}
  calcula(h){const o=this.o,t=lim(h-o.t,0,TOPE),c=Math.min(t,AC);let k=1;if(o.aX*o.X+o.aZ*o.Z<0){/* frenando no se echa a andar hacia atrás */const A=Math.hypot(o.aX,o.aZ)*c,V=Math.hypot(o.X,o.Z);if(A>V)k=V/A}const q=k*(c*c/2+c*(t-c));return{x:o.x+o.X*t+o.aX*q,z:o.z+o.Z*t+o.aZ*q,yaw:o.yaw+o.w*c,t}}
  en(h){const b=this.calcula(h),k=Math.exp(-(h-this.h)/SUAVE);b.x+=this.e[0]*k;b.z+=this.e[1]*k;b.yaw+=this.e[2]*k;return b}
  /** Golpe visto aquí: se nota ya, sin esperar a que lo cuente su móvil. */
  empuja(dX,dZ,h){if(!this.o)return;const a=this.en(h);this.o={...this.o,t:h,x:a.x,z:a.z,yaw:a.yaw,X:this.o.X+dX,Z:this.o.Z+dZ,aX:0,aZ:0};this.h=h;this.e=[0,0,0]}}
/** Velocidad y aceleración propias, medidas por lo que el coche se ha movido de verdad: incluye ventajas, empujones y rebufo. */
export class Mide{constructor(){this.p=null;this.X=this.Z=this.aX=this.aZ=0}
  sigue(x,z,dt){const p=this.p;this.p=[x,z];if(!p||dt<=0)return;const X=(x-p[0])/dt,Z=(z-p[1])/dt;if(Math.hypot(X,Z)>110){this.X=this.Z=this.aX=this.aZ=0;return}const k=Math.min(1,dt*13);this.aX=lim(this.aX+((X-this.X)/dt-this.aX)*k,-16,16);this.aZ=lim(this.aZ+((Z-this.Z)/dt-this.aZ)*k,-16,16);this.X=X;this.Z=Z}}
