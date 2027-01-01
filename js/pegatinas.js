// Pegatinas: catálogo por paquetes, dibujadas aquí con código, y su colocación sobre la chapa. Marcas y comercios son inventados: no hay logotipos ni marcas reales.
import * as T from '../vendor/three.min.js';import {lim} from './mapa.js';
const PI=Math.PI,OV='Overpass,sans-serif',AL='"Alegreya SC",serif';
// ---------- Ayudas de dibujo. Cada pegatina se dibuja en un lienzo de 200 de ancho por 200/a de alto
const tx=(g,t,x,y,s,c,f=OV,w=900,mx)=>{g.font=`${w} ${s}px ${f}`;g.textAlign='center';g.textBaseline='middle';g.fillStyle=c;const q=mx?Math.min(1,mx/g.measureText(t).width):1;g.save();g.translate(x,y);g.scale(q,1);g.fillText(t,0,0);g.restore()};
const ca=(g,x,y,w,h,r,c)=>{g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()};
const po=(g,l,c)=>{g.fillStyle=c;g.beginPath();for(let i=0;i<l.length;i+=2)g.lineTo(l[i],l[i+1]);g.closePath();g.fill()};
const ci=(g,x,y,r,c)=>{g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,7);g.fill()};
const tr=(g,d,c,w=0)=>{const p=new Path2D(d);if(w){g.strokeStyle=c;g.lineWidth=w;g.lineCap=g.lineJoin='round';g.stroke(p)}else{g.fillStyle=c;g.fill(p)}};
/** Cartel de patrocinador: dos líneas sobre fondo de color. */
const cartel=(a,b,fo,c1,c2,f=OV,forma=0)=>(g,W,H)=>{if(forma==1)po(g,[14,4,W-4,4,W-14,H-4,4,H-4],fo);else if(forma==2){g.fillStyle=fo;g.beginPath();g.ellipse(W/2,H/2,W/2-4,H/2-4,0,0,7);g.fill()}else ca(g,4,4,W-8,H-8,10,fo);if(b){tx(g,a,W/2,H*.38,H*.40,c1,f,900,W*(forma==2?.66:.84));tx(g,b,W/2,H*.73,H*.24,c2,OV,900,W*(forma==2?.6:.84))}else tx(g,a,W/2,H*.54,H*.56,c1,f,900,W*.86)};
// ---------- Catálogo: [clave, nombre, ancho/alto, metros de ancho, dibujo, sin borde blanco, tiene sentido de la marcha (morro a la izquierda)]
const RALLY=[
['num','Dorsal',1,.5,(g,W,H,x)=>{ca(g,6,6,188,188,16,'#fff');g.strokeStyle='#14181c';g.lineWidth=5;g.strokeRect(13,13,174,174);ca(g,13,13,174,30,0,'#c8231c');tx(g,'RALLY DE NERVA',100,30,19,'#fff',OV,900,160);tx(g,String(x||21),100,112,112,'#14181c',OV,900,150)},1],
['cuad','Banda de cuadros',5,1.5,(g,W,H)=>{for(let i=0;i<20;i++)for(let j=0;j<4;j++){g.fillStyle=(i+j)&1?'#fff':'#111';g.fillRect(i*10,j*10,10,10)}},1],
['raya','Tres rayas',7,2.1,(g,W,H)=>{const h=H/3;po(g,[h*2,0,W,0,W,h*.82,h*1.4,h*.82],'#c8231c');po(g,[h*1.3,h,W,h,W,h*1.82,h*.7,h*1.82],'#e0a11b');po(g,[h*.6,h*2,W,h*2,W,h*2.82,0,h*2.82],'#1d4c9c')},1,1],
['rayo','Rayo',3,1.1,(g,W,H)=>{po(g,[0,H*.62,118,0,104,H*.36,W,H*.22,78,H,94,H*.56],'#e0a11b');po(g,[22,H*.6,106,10,92,H*.44,176,H*.3,90,H*.84,104,H*.49],'#c8231c')},0,1],
['estr','Estrella',1,.42,(g)=>{const l=[];for(let i=0;i<10;i++){const r=i&1?40:94,a=i*PI/5-PI/2;l.push(100+Math.cos(a)*r,104+Math.sin(a)*r)}po(g,l,'#1d4c9c');ci(g,100,104,30,'#fff')}],
['ganc','Gancho de remolque',1.1,.16,(g,W,H)=>{po(g,[100,8,192,H-8,8,H-8],'#c8231c');tr(g,'M100 62v34a17 17 0 1 1-17 17','#fff',13)}],
['cort','Cortacorriente',1.1,.16,(g,W,H)=>{po(g,[100,8,192,H-8,8,H-8],'#1d4c9c');po(g,[108,54,78,116,98,116,90,160,124,98,104,98],'#ff5a36')}],
['tuer','Aceites La Tuerca',2.4,.55,(g,W,H)=>{ca(g,4,4,W-8,H-8,12,'#f2c11d');const l=[];for(let i=0;i<6;i++)l.push(40+Math.cos(i*PI/3)*27,H/2+Math.sin(i*PI/3)*27);po(g,l,'#14181c');ci(g,40,H/2,12,'#f2c11d');tx(g,'LA TUERCA',130,H*.4,25,'#14181c',OV,900,112);tx(g,'aceites de motor',130,H*.7,14,'#14181c',OV,700,112)}],
['paco','Neumáticos Paco',2.4,.55,(g,W,H)=>{ca(g,4,4,W-8,H-8,12,'#14181c');ci(g,42,H/2,29,'#3b4248');ci(g,42,H/2,15,'#dfe4e8');ci(g,42,H/2,5,'#14181c');tx(g,'PACO',132,H*.4,32,'#fff',OV,900,110);tx(g,'pincha y corre',132,H*.72,14,'#f2c11d',OV,700,108)}],
['fren','Frenos Ya Si Eso',2.8,.6,cartel('YA SI ESO','frenos y discos','#c8231c','#fff','#ffe3a0',OV,1)],
['chis','Bujías El Chispazo',2.8,.6,cartel('EL CHISPAZO','bujías de las buenas','#1d4c9c','#ffd34d','#fff',OV,2)],
['bach','Amortiguadores El Bache',2.8,.6,cartel('EL BACHE','amortiguadores','#2f7d4f','#fff','#d9f2c9',OV,1)],
['embr','Embragues Quemao',2.8,.6,cartel('QUEMAO','embragues','#e8641b','#14181c','#fff',OV,0)],
['para','Parasol «Nerva»',7,1.25,(g,W,H)=>{ca(g,0,0,W,H,0,'#14181c');tx(g,'NERVA',W/2,H*.56,H*.84,'#fff',OV,900,150);for(const x of[12,24,176,188])po(g,[x-5,H,x+1,0,x+7,0,x+1,H],'#c8231c')},1],
];
const MANITAS=[
['mani','El Manitas',2.4,.6,(g,W,H)=>{ca(g,4,4,W-8,H-8,8,'#2b6a3c');tr(g,'M22 62 46 38M40 24a15 15 0 0 1 20 20','#f2c11d',9);tx(g,'EL MANITAS',132,H*.42,26,'#fff',OV,900,116);tx(g,'tú mismo, campeón',132,H*.72,13,'#f2c11d',OV,700,116)}],
['tala','Taladro',1.25,.34,(g,W,H)=>{ca(g,20,38,92,44,12,'#2f7d4f');ca(g,112,46,30,28,3,'#3b4248');po(g,[142,54,188,58,188,62,142,66],'#aeb6bd');po(g,[40,80,72,80,64,132,30,132],'#2f7d4f');ca(g,22,128,52,22,5,'#14181c');ca(g,70,84,12,18,3,'#c8231c');for(let i=0;i<4;i++)ca(g,30+i*9,50,4,20,2,'#1d4f31')}],
['llav','Llave inglesa',2.6,.42,(g,W,H)=>{ca(g,48,H/2-9,120,18,9,'#aeb6bd');ci(g,40,H/2,28,'#aeb6bd');g.save();g.translate(30,H/2);g.rotate(-.35);ca(g,-32,-10,40,20,2,'#5b646c');g.restore();ci(g,166,H/2,15,'#aeb6bd');ci(g,166,H/2,7,'#5b646c')}],
['cint','Cinta americana',1,.34,(g)=>{ci(g,96,100,82,'#8b949b');ci(g,96,100,50,'#c9a36a');ci(g,96,100,42,'#3b2f22');po(g,[96,182,190,182,182,172,190,162,182,152,150,152],'#8b949b')}],
['casc','Casco de obra',1.25,.34,(g,W,H)=>{g.fillStyle='#f2b81d';g.beginPath();g.arc(100,108,74,PI,0);g.fill();ca(g,10,104,180,20,10,'#e09a10');ca(g,86,26,28,78,8,'#ffd34d')}],
['gara','Garantía: ninguna',2.2,.5,(g,W,H)=>{ca(g,4,4,W-8,H-8,8,'#f4f1e6');g.strokeStyle='#c8231c';g.lineWidth=5;g.strokeRect(12,12,W-24,H-24);tx(g,'GARANTÍA',100,34,22,'#c8231c',OV,900,150);tx(g,'ninguna',100,60,26,'#14181c',AL,800,150)}],
['juev','Oferta del jueves',1.4,.44,(g,W,H)=>{const l=[];for(let i=0;i<32;i++){const r=i&1?.84:1,a=i*PI/16;l.push(100+Math.cos(a)*97*r,H/2+Math.sin(a)*(H/2-3)*r)}po(g,l,'#f2c11d');tx(g,'SOLO EL',100,44,18,'#14181c',OV,900,120);tx(g,'JUEVES',100,76,36,'#c8231c',OV,900,140);tx(g,'hasta fin de radial',100,104,13,'#14181c',OV,700,116)}],
['peli','Peligro: manitas',1.1,.36,(g,W,H)=>{po(g,[100,6,194,H-8,6,H-8],'#14181c');po(g,[100,28,174,H-20,26,H-20],'#f2c11d');ca(g,92,70,16,52,7,'#14181c');ci(g,100,140,9,'#14181c')}],
['sobr','Me han sobrado piezas',2.6,.62,cartel('ME HAN SOBRADO','tres tornillos y un muelle','#14181c','#8fe08a','#fff',OV,0)],
];
const SUPER=[
['paqu','Ultramarinos Paqui',2.3,.62,(g,W,H)=>{ca(g,4,4,W-8,H-8,10,'#f4f1e6');for(let i=0;i<8;i++){g.fillStyle=i&1?'#f4f1e6':'#c8231c';g.beginPath();g.moveTo(4+i*24,4);g.lineTo(28+i*24,4);g.lineTo(28+i*24,20);g.arc(16+i*24,20,12,0,PI);g.fill()}tx(g,'Paqui',100,50,32,'#1d4c9c',AL,800,150);tx(g,'ultramarinos finos',100,73,13,'#14181c',OV,700,150)}],
['boti','Súper El Botijo',2.3,.62,(g,W,H)=>{ca(g,4,4,W-8,H-8,10,'#1f8a5b');tr(g,'M24 62c-8-22 6-32 20-32s28 10 20 32c-6 12-34 12-40 0zM40 30v-8h8v8M58 36l12-8','#d98a4e');tr(g,'M34 26a10 10 0 0 1 20 0','#d98a4e',5);tx(g,'El Botijo',132,38,28,'#fff',AL,800,116);tx(g,'súper, pero súper',132,63,13,'#ffe08a',OV,700,112)}],
['arsa','Hiper Arsa',2.6,.64,(g,W,H)=>{ca(g,4,4,W-8,H-8,38,'#6b2f8f');tx(g,'HIPER',46,H*.54,20,'#ffd34d',OV,900,56);tx(g,'¡ARSA!',133,H*.54,38,'#fff',OV,900,96)}],
['mita','A mitad de precio',1,.36,(g)=>{ci(g,100,100,94,'#c8231c');tx(g,'-50%',100,92,68,'#fff',OV,900,160);tx(g,'de frenada',100,136,22,'#ffe08a',OV,900,130)}],
['tres','3x2',1.5,.36,(g,W,H)=>{ca(g,4,4,W-8,H-8,14,'#f2c11d');tx(g,'3x2',100,54,76,'#c8231c',OV,900,170);tx(g,'en curvas',100,104,22,'#14181c',OV,900,150)}],
['barr','Código de barras',1.5,.34,(g,W,H)=>{ca(g,2,2,W-4,H-4,4,'#fff');let x=16;for(const w of[4,2,6,2,3,5,2,2,7,3,2,4,6,2,3,2,5,3,2,6,2,4]){g.fillStyle='#111';g.fillRect(x,14,w,84);x+=w+(w%3)+2}tx(g,'1 2 3 0 9 1 9 6 6',100,114,15,'#111',OV,700,160)}],
['carr','Carrito',1.15,.36,(g,W,H)=>{tr(g,'M14 26h26l22 84h92M50 50h130l-18 48H62','#5b646c',9);for(let i=1;i<5;i++)tr(g,`M${54+i*24} 52l${-2-i} 44`,'#5b646c',5);ci(g,76,138,14,'#14181c');ci(g,142,138,14,'#14181c');ci(g,76,138,5,'#dfe4e8');ci(g,142,138,5,'#dfe4e8')}],
['jamo','Jamón',1.5,.46,(g,W,H)=>{tr(g,'M10 92c-4-40 34-78 84-72 34 4 48 22 92 26 8 1 8 14 0 15-42 4-58 50-112 56-36 4-60-2-64-25z','#8a3b2a');tr(g,'M22 90c0-28 30-58 70-54 22 2 32 12 50 20-20 10-34 40-70 46-28 4-48 4-50-12z','#c8564a');tr(g,'M34 88c4-22 28-40 54-38M50 98c10-16 30-26 50-26','#f2d3c2',5);ca(g,172,44,24,18,3,'#14181c')}],
['cola','¿Última en la cola?',2.3,.58,cartel('¿LA ÚLTIMA?','pues voy detrás de usted','#1d4c9c','#fff','#ffd34d',OV,0)],
['bols','Bolsa no, gracias',1,.34,(g)=>{ca(g,36,66,128,122,8,'#e9eef3');tr(g,'M66 84V54a34 34 0 0 1 68 0v30','#8b949b',9);tx(g,'10 cts.',100,118,30,'#c8231c',OV,900,110);tx(g,'qué robo',100,152,20,'#14181c',OV,900,110)}],
];
const PUEBLO=[
['lapu','La Puebla del Río',2.6,.7,(g,W,H)=>{ca(g,2,2,W-4,H-4,3,'#f7f4ea');g.strokeStyle='#1d4c9c';g.lineWidth=5;g.strokeRect(9,9,W-18,H-18);tx(g,'LA PUEBLA',100,32,25,'#1d4c9c',AL,800,160);tx(g,'DEL RÍO',100,54,20,'#1d4c9c',AL,800,120)},1],
['ner','Nerva',2.6,.6,(g,W,H)=>{ca(g,2,2,W-4,H-4,3,'#8a2f22');g.strokeStyle='#e0a11b';g.lineWidth=5;g.strokeRect(9,9,W-18,H-18);tx(g,'NERVA',100,H*.54,42,'#f7e9c8',AL,800,160)},1],
['mala','Malacate',1,.4,(g)=>{tr(g,'M100 44 40 186M100 44l60 142M60 138h80M74 104h52M60 138l66-34M140 138l-66-34','#7a2c1e',10);g.strokeStyle='#14181c';g.lineWidth=9;g.beginPath();g.arc(100,44,32,0,7);g.stroke();tr(g,'M100 14v60M70 44h60M79 23l42 42M121 23 79 65','#14181c',4)}],
['espi','Espiga de arroz',1,.36,(g)=>{tr(g,'M62 190C72 120 92 70 134 22','#5f8a2f',7);g.fillStyle='#e0b53a';for(let i=0;i<7;i++){const t=i/7,x=74+t*58+t*t*6,y=142-t*118;for(const s of[-1,1]){g.beginPath();g.ellipse(x+s*15,y+4,17,7.5,s*.62-.5,0,7);g.fill()}}}],
['cang','Cangrejo del río',1.1,.38,(g,W,H)=>{const c='#c8331c';g.fillStyle=c;g.beginPath();g.ellipse(100,92,26,40,0,0,7);g.fill();for(let i=0;i<4;i++){ca(g,80+i*2,124+i*11,40-i*4,12,5,i&1?c:'#a82614');for(const s of[-1,1])tr(g,`M${100+s*22} ${78+i*13}l${s*34} ${6+i*5}`,c,6)}po(g,[76,168,124,168,112,180,88,180],c);for(const s of[-1,1]){tr(g,`M${100+s*18} 62L${100+s*50} 40`,c,10);g.fillStyle=c;g.beginPath();g.ellipse(100+s*62,26,22,13,s*-.7,0,7);g.fill();tr(g,`M${100+s*8} 54L${100+s*20} 8`,c,3);ci(g,100+s*11,58,5,'#111')}}],
['faro','Farolillo',1,.34,(g)=>{const c=['#c8231c','#fff','#2f7d4f','#fff','#c8231c','#fff'];for(let i=0;i<8;i++){const y=46+i*13,w=Math.sin((i+.9)/8.8*PI)*74+12;ca(g,100-w,y,w*2,14,6,c[i%6])}ca(g,76,34,48,14,3,'#e0a11b');ca(g,76,148,48,12,3,'#e0a11b');tr(g,'M100 34V12M88 162v22M100 162v26M112 162v22','#e0a11b',5)}],
['nara','Naranja',1,.32,(g)=>{ci(g,100,110,76,'#f28a1a');g.globalAlpha=.25;ci(g,76,84,26,'#fff');g.globalAlpha=1;tr(g,'M100 36c8-22 36-28 60-20-10 24-38 32-60 20z','#2f7d4f');tr(g,'M100 44V28','#5b3d1e',7)}],
['somb','Sombrero cordobés',1.9,.42,(g,W,H)=>{g.fillStyle='#14181c';g.beginPath();g.ellipse(100,78,94,20,0,0,7);g.fill();po(g,[52,16,148,16,152,76,48,76],'#14181c');ca(g,49,56,102,13,0,'#c8231c')}],
['botj','Botijo',1,.34,(g)=>{tr(g,'M34 126c0-44 30-66 66-66s66 22 66 66c0 36-26 56-66 56s-66-20-66-56z','#dca06a');tr(g,'M78 60a22 30 0 0 1 44 0','#dca06a',12);tr(g,'M52 78 30 50M148 76l20-20','#dca06a',15);g.globalAlpha=.3;tr(g,'M52 120c2-24 14-38 30-42','#fff',9)}],
['toro','Peligro, toro',1.1,.36,(g,W,H)=>{po(g,[100,6,194,H-8,6,H-8],'#c8231c');po(g,[100,32,170,H-22,30,H-22],'#fff');tr(g,'M56 138l3-19c-5-11 0-22 12-24 10-2 20-1 30-6 11-5 22-4 29 3l10 5c6 1 7 6 4 10-4 5-10 6-16 5l-6 5-2 21h-8l-2-17c-11 4-21 4-31 0l-6 17h-8l2-18c-4 3-6 8-5 18z','#14181c');tr(g,'M128 91c6-4 9-10 20-12M58 104c-9 4-11 12-10 21','#14181c',4);g.fillStyle='#14181c'}],
];
const GUASA=[
['aner','A Nerva o ná',2.5,.62,cartel('A NERVA','o ná','#14181c','#ffd34d','#fff',AL,0)],
['cuna','Mi cuñao va de copiloto',2.5,.66,cartel('MI CUÑAO','va de copiloto','#1d4c9c','#fff','#ffd34d',OV,0)],
['sueg','Suegra a bordo',1,.36,(g)=>{g.save();g.translate(100,100);g.rotate(PI/4);ca(g,-68,-68,136,136,10,'#f2c11d');g.restore();tx(g,'SUEGRA',100,86,31,'#14181c',OV,900,130);tx(g,'a bordo',100,116,25,'#14181c',OV,900,110)}],
['ea','Ea',1.3,.34,(g,W,H)=>{ca(g,4,4,W-8,104,36,'#2f7d4f');po(g,[46,104,92,104,38,148],'#2f7d4f');tx(g,'Ea.',100,58,76,'#fff',AL,800,150)}],
['vend','Se vende (no)',2.1,.56,(g,W,H)=>{ca(g,4,4,W-8,H-8,4,'#e8641b');tx(g,'SE VENDE',100,38,33,'#fff',OV,900,170);tx(g,'mentira',100,70,22,'#14181c',AL,800,120)}],
['pote','Potencia: la justa',2.5,.62,cartel('LA JUSTA','potencia homologada','#f4f1e6','#c8231c','#14181c',OV,0)],
['ojos','Ojos',2,.5,(g,W,H)=>{for(const s of[-1,1]){g.fillStyle='#fff';g.beginPath();g.ellipse(100+s*46,50,44,44,0,0,7);g.fill();g.strokeStyle='#14181c';g.lineWidth=5;g.stroke();ci(g,100+s*46+12,58,19,'#14181c');ci(g,100+s*46+18,51,6,'#fff')}}],
['dien','Dientes',2.4,.7,(g,W,H)=>{tr(g,`M6 14C60 40 140 40 194 14 190 62 150 78 100 78S10 62 6 14z`,'#8a1a14');for(let i=0;i<9;i++){const x=22+i*19.5,y=22+Math.sin(i/8*PI)*13;po(g,[x-9,y,x+9,y,x,y+19],'#fff');if(i>0&&i<8)po(g,[x-8,y+44-Math.abs(i-4)*3,x+8,y+44-Math.abs(i-4)*3,x,y+27],'#fff')}}],
['lent','Voy despacio',2.5,.62,cartel('VOY DESPACIO','porque quiero','#6b2f8f','#fff','#ffd34d',OV,2)],
['fueg','Llamas',3,1.2,(g,W,H)=>{tr(g,'M0 66V6c22 2 34 14 60 8 24-6 44-16 78-12-16 6-26 10-32 18 26-6 52-4 92 6-34 2-52 8-66 18 20-2 36 2 54 10-44-2-70 8-104 12H0z','#e8641b');tr(g,'M0 58V16c20 2 30 12 54 8 14-2 26-8 42-10-10 8-16 14-18 20 22-6 42-4 64 0-26 4-40 10-52 18-20 6-44 6-90 6z','#f2c11d')},0,1],
];
/** pts: puntos con los que se abre cada paquete en la edición de venta. En la de amigos está todo abierto. */
export const PAQUETES=[{k:'rally',n:'Rally',pts:0,l:RALLY},{k:'mani',n:'Bricolaje',pts:5000,l:MANITAS},{k:'super',n:'Súper de barrio',pts:12000,l:SUPER},{k:'pueb',n:'Del pueblo',pts:20000,l:PUEBLO},{k:'guas',n:'Guasa',pts:30000,l:GUASA}];
const TXT=['txt','Tu texto',4,.9,(g,W,H,x,c)=>{/* filete de contraste, para que se lea sobre cualquier pintura */x=x||'TU TEXTO';g.font=`900 ${H*.84}px ${OV}`;const q=Math.min(1,(W-14)/g.measureText(x).width);g.save();g.translate(W/2,H*.56);g.scale(q,1);g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.lineWidth=H*.13;g.strokeStyle=c==1||c==4||c==5||c==2?'#fff':'#14181c';g.strokeText(x,0,0);g.restore();tx(g,x,W/2,H*.56,H*.84,COLT[c]||COLT[0],OV,900,W-14)}];
export const COLT=['#ffffff','#14181c','#c8231c','#f2c11d','#1d4c9c','#2f7d4f'];
const POR=new Map([...PAQUETES.flatMap(p=>p.l),TXT].map(l=>[l[0],{id:l[0],n:l[1],a:l[2],s:l[3],d:l[4],liso:l[5],dir:l[6]}]));
export const pegatina=id=>POR.get(id);
export const MAX=14,LADOS='IDTFR';
/** Una pegatina puesta: [clave, lado, a, b, metros de ancho, giro, los dos lados, texto o número, color]. */
export function limpia(l){if(!Array.isArray(l))return[];return l.slice(0,MAX).filter(p=>Array.isArray(p)&&POR.has(p[0])&&LADOS.includes(p[1])&&typeof p[1]=='string'&&p[1].length==1&&p.slice(2,6).every(Number.isFinite)).map(p=>[p[0],p[1],lim(p[2],-3,3),lim(p[3],-3,3),lim(p[4],.08,2.4),lim(p[5],-3.2,3.2),p[6]?1:0,String(p[7]??'').replace(/[^\p{L}\p{N} .,:;!¡?¿%€+&'ºª-]/gu,'').slice(0,14),lim(p[8]|0,0,COLT.length-1)])}
/** Dibuja una pegatina en un lienzo cuadrado de n píxeles, con el borde blanco de las troqueladas. Devuelve el hueco que ocupa: [x, y, ancho, alto] de 0 a 1. */
export function dibuja(c,n,X,Y,p,x,col){const g=c.getContext('2d'),q=document.createElement('canvas');q.width=q.height=n;const m=p.liso?1:n*.035,an=p.a>=1?n-2*m:(n-2*m)*p.a,al=an/p.a,k=an/200,h=q.getContext('2d');h.translate((n-an)/2,(n-al)/2);h.scale(k,k);h.save();p.d(h,200,200/p.a,x,col);h.restore();
  if(!p.liso&&p.id!='txt'){const b=document.createElement('canvas');b.width=b.height=n;const s=b.getContext('2d');for(let i=0;i<16;i++)s.drawImage(q,Math.cos(i*PI/8)*m*.9,Math.sin(i*PI/8)*m*.9);s.globalCompositeOperation='source-in';s.fillStyle='#fff';s.fillRect(0,0,n,n);g.drawImage(b,X,Y)}g.drawImage(q,X,Y);return[(n-an-2*m)/2/n,(n-al-2*m)/2/n,(an+2*m)/n,(al+2*m)/n]}
// ---------- Chapa: para cada lado, a qué distancia está la carrocería, en una rejilla de 2,5 cm. Se calcula una vez por modelo
const PA=.025,perfiles=new Map();
/** Ejes de cada lado: h, hacia la derecha de quien mira; v, hacia arriba; d, hacia fuera. */
const EJ={I:{h:[0,0,-1],v:[0,1,0],d:[1,0,0]},D:{h:[0,0,1],v:[0,1,0],d:[-1,0,0]},T:{h:[1,0,0],v:[0,0,-1],d:[0,1,0]},F:{h:[1,0,0],v:[0,1,0],d:[0,0,1]},R:{h:[-1,0,0],v:[0,1,0],d:[0,0,-1]}};
const pr=(e,x,y,z)=>e[0]*x+e[1]*y+e[2]*z;
/** Quita lo que sobresale de la chapa y mide menos de 35 cm, como los retrovisores: la pegatina pasa por debajo. */
function alisa(D,nu,nv){const R=7,fil=(S,mx)=>{for(const[pa,n,m,q]of[[1,nu,nv,nu],[nu,nv,nu,1]]){const O=new Float32Array(S.length);for(let j=0;j<m;j++)for(let i=0;i<n;i++){let b=mx?-99:99;for(let t=Math.max(0,i-R);t<=Math.min(n-1,i+R);t++){const v=S[j*q+t*pa];if(v>-50)b=mx?Math.max(b,v):Math.min(b,v)}O[j*q+i*pa]=b==99?-99:b}S=O}return S},A=fil(fil(D,false),true);for(let i=0;i<D.length;i++)if(D[i]>-50&&A[i]>-50&&D[i]>A[i]+.045)D[i]=A[i]}
function perfil(id,car){let P=perfiles.get(id);if(P)return P;/* sobre el modelo original, sin colocar ni abollar */car.updateWorldMatrix(true,true);const inv=new T.Matrix4(),V=new T.Vector3(),tri=[];car.traverse(q=>{if(!q.isMesh)return;const M=new T.Matrix4().multiplyMatrices(inv,q.matrixWorld),a=q.geometry.attributes.position,ix=q.geometry.index,n=ix?ix.count:a.count;for(let i=0;i<n;i++){V.fromBufferAttribute(a,ix?ix.getX(i):i).applyMatrix4(M);tri.push(V.x,V.y,V.z)}});
  P={};for(const k in EJ){const{h,v,d}=EJ[k];let u0=9,u1=-9,v0=9,v1=-9;const N=tri.length/3,S=new Float32Array(N*3);for(let i=0;i<N;i++){const x=tri[i*3],y=tri[i*3+1],z=tri[i*3+2],a=pr(h,x,y,z),b=pr(v,x,y,z);S[i*3]=a;S[i*3+1]=b;S[i*3+2]=pr(d,x,y,z);u0=Math.min(u0,a);u1=Math.max(u1,a);v0=Math.min(v0,b);v1=Math.max(v1,b)}const nu=Math.ceil((u1-u0)/PA)+1,nv=Math.ceil((v1-v0)/PA)+1,D=new Float32Array(nu*nv).fill(-99);
    for(let t=0;t<N*3;t+=9){const ax=(S[t]-u0)/PA,ay=(S[t+1]-v0)/PA,az=S[t+2],bx=(S[t+3]-u0)/PA,by=(S[t+4]-v0)/PA,bz=S[t+5],cx=(S[t+6]-u0)/PA,cy=(S[t+7]-v0)/PA,cz=S[t+8],A=(bx-ax)*(cy-ay)-(cx-ax)*(by-ay);if(Math.abs(A)<1e-6)continue;for(let j=Math.max(0,Math.ceil(Math.min(ay,by,cy)-.01));j<=Math.min(nv-1,Math.max(ay,by,cy)+.01);j++)for(let i=Math.max(0,Math.ceil(Math.min(ax,bx,cx)-.01));i<=Math.min(nu-1,Math.max(ax,bx,cx)+.01);i++){const w1=((bx-i)*(cy-j)-(cx-i)*(by-j))/A,w2=((cx-i)*(ay-j)-(ax-i)*(cy-j))/A,w3=1-w1-w2;if(w1<-.01||w2<-.01||w3<-.01)continue;const z=w1*az+w2*bz+w3*cz;if(z>D[j*nu+i])D[j*nu+i]=z}}
    if(k=='I'||k=='D')alisa(D,nu,nv);P[k]={u0,v0,nu,nv,D}}perfiles.set(id,P);return P}
function hondo(m,a,b){const x=(a-m.u0)/PA,y=(b-m.v0)/PA,i=Math.floor(x),j=Math.floor(y);if(i<0||j<0||i>=m.nu-1||j>=m.nv-1)return NaN;const D=m.D,q=j*m.nu+i,z=[D[q],D[q+1],D[q+m.nu],D[q+m.nu+1]],mx=Math.max(...z);if(mx<-50)return NaN;for(let n=0;n<4;n++)if(z[n]<mx-.12)z[n]=mx;const fx=x-i,fy=y-j;return(z[0]*(1-fx)+z[1]*fx)*(1-fy)+(z[2]*(1-fx)+z[3]*fx)*fy}
/** Pega en la chapa todas las pegatinas de una lista en una sola malla. grande: textura de detalle para el coche propio. sel: la elegida, con su marco. */
export function malla(id,car,lista,{grande=false,sel=-1}={}){if(!lista?.length)return null;const P=perfil(id,car),n=grande?256:128,f=4,C=document.createElement('canvas');C.width=C.height=n*f;const sit=new Map(),G={p:[],u:[],i:[]},L=[];
  lista.forEach((q,k)=>{const d=POR.get(q[0]);if(!d)return;const cl=q[0]+'|'+q[7]+'|'+q[8];let s=sit.get(cl);if(!s){const m=sit.size;if(m>=f*f)return;s={x:m%f,y:m/f|0};s.r=dibuja(C,n,s.x*n,s.y*n,d,q[7],q[8]);sit.set(cl,s)}
    for(const[la,si]of q[6]&&(q[1]=='I'||q[1]=='D')?[[q[1],1],[q[1]=='I'?'D':'I',-1]]:[[q[1],1]]){const{h,v,d:o}=EJ[la],m=P[la],W=q[4],H=W/d.a,nx=Math.max(4,Math.min(26,Math.round(W/.07))),ny=Math.max(4,Math.min(14,Math.round(H/.07))),c=Math.cos(q[5]),z=Math.sin(q[5])*si,gi=d.dir&&la=='D',b0=G.p.length/3,Z=[];
      const punto=(s0,t0,e)=>{const a=q[2]*si+s0*c-t0*z,b=q[3]+s0*z+t0*c,w=hondo(m,a,b)+e;return[w,h[0]*a+v[0]*b+o[0]*w,h[1]*a+v[1]*b+o[1]*w,h[2]*a+v[2]*b+o[2]*w]};
      for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){const r=punto((i/nx-.5)*W,(j/ny-.5)*H,.009);Z.push(r[0]);G.p.push(...(Number.isNaN(r[0])?[0,0,0]:r.slice(1)));G.u.push((s.x+s.r[0]+s.r[2]*(gi?1-i/nx:i/nx))/f,1-(s.y+s.r[1]+s.r[3]*(1-j/ny))/f)}
      for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const a=j*(nx+1)+i,e=[a,a+1,a+nx+1,a+nx+2],w=e.map(x=>Z[x]);if(w.some(Number.isNaN)||Math.max(...w)-Math.min(...w)>.16)continue;G.i.push(b0+e[0],b0+e[1],b0+e[2],b0+e[1],b0+e[3],b0+e[2])}
      if(k==sel&&si>0){const l=[];for(const[x0,y0,x1,y1]of[[-1,-1,1,-1],[1,-1,1,1],[1,1,-1,1],[-1,1,-1,-1]])for(let i=0;i<12;i++)for(const t of[i/12,(i+1)/12]){const r=punto((x0+(x1-x0)*t)*(W/2+.02),(y0+(y1-y0)*t)*(H/2+.02),.02);l.push(Number.isNaN(r[0])?null:r.slice(1))}for(let i=0;i<l.length;i+=2)if(l[i]&&l[i+1]&&Math.hypot(l[i][0]-l[i+1][0],l[i][1]-l[i+1][1],l[i][2]-l[i+1][2])<.3)L.push(...l[i],...l[i+1])}}});
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(G.p,3));g.setAttribute('uv',new T.Float32BufferAttribute(G.u,2));g.setIndex(G.i);g.computeVertexNormals();const t=new T.CanvasTexture(C);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;const m=new T.Mesh(g,new T.MeshStandardMaterial({map:t,roughness:.38,metalness:.05,transparent:true,alphaTest:.04,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-3}));m.renderOrder=2;m.name='pegatinas';
  if(L.length){const q=new T.BufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute(L,3));const li=new T.LineSegments(q,new T.LineBasicMaterial({color:0xffd34d}));li.name='marco';m.add(li)}
  m.fuera=()=>{m.removeFromParent();t.dispose();m.traverse(q=>{q.geometry.dispose();q.material.dispose()})};return m}
/** Lado y coordenadas de un punto de la carrocería: p y n, punto y normal en el coche. */
export function situa(p,n){const a=Math.abs(n.x),b=n.y*1.05,c=Math.abs(n.z),k=b>a&&b>c?'T':a>=c?(n.x>0?'I':'D'):n.z>0?'F':'R',{h,v}=EJ[k];return[k,+pr(h,p.x,p.y,p.z).toFixed(3),+pr(v,p.x,p.y,p.z).toFixed(3)]}
/** La que hay debajo de un punto, o -1. */
export function debajo(lista,k,a,b){for(let i=lista.length-1;i>=0;i--){const q=lista[i],es=q[1]==k,op=q[6]&&(k=='I'||k=='D')&&(q[1]=='I'||q[1]=='D');if(!es&&!op)continue;const x=a-q[2]*(es?1:-1),y=b-q[3],c=Math.cos(q[5]),s=Math.sin(q[5])*(es?1:-1),d=POR.get(q[0]);if(Math.abs(x*c+y*s)<q[4]/2+.02&&Math.abs(-x*s+y*c)<q[4]/d.a/2+.02)return i}return-1}
