// Aligera los coches de Garaje para el juego: fusiona por material, separa ruedas y simplifica.
// Uso: node fuente/coches.mjs CARPETA_GARAJE  ->  modelos/*.glb
import {NodeIO,Document} from '@gltf-transform/core';import {ALL_EXTENSIONS,EXTMeshoptCompression,KHRMeshQuantization} from '@gltf-transform/extensions';import * as F from '@gltf-transform/functions';
import {MeshoptDecoder,MeshoptEncoder,MeshoptSimplifier} from 'meshoptimizer';import * as T from 'three';import {mergeVertices,mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
await Promise.all([MeshoptDecoder.ready,MeshoptEncoder.ready,MeshoptSimplifier.ready]);
const dir=process.argv[2],solo=process.argv[3];const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder,'meshopt.encoder':MeshoptEncoder});
const COL={plastico:0x303438,oscuro:0x1a1d20,negro:0x14171a,goma:0x212427,surco:0x070809,grismate:0x878d92,interior:0x3a4045,asientos:0x4b5359,techo:0x8d9191,salpicadero:0x2a2f33,madera:0x33383c,asiento:0x2f3337,cromo:0xd4d9dc,espejo:0xcfd8dd,reflector:0xdfe5e8,fondopiloto:0xb9a7a7,acero:0x8e9498,aluminio:0x9ea4a7,fundicion:0x4b4e50,llanta:0x3a3e42,llantaplata:0xc4cacd,disco:0x8f9497,blanco:0xe3e6e6,matricula:0xffffff,ambar:0xe87a12,led:0xffffff,ledrojo:0xff3b30,azul:0x1d426b,plastico2:0x62686c,gris:0x878d92};
// grupo de cada material
const gr=m=>/^pintura/.test(m)?'pintura':/vidrio(coche|humo)?$/.test(m)&&m!='rojovidrio'?'vidrio':m=='faro'||m=='reflector'?'faro':m=='rojovidrio'||m=='ledrojo'?'piloto':m=='matricula'?'matricula':/llanta/.test(m)?'llanta':/cromo|espejo/.test(m)?'cromo':'mate';
const PRES={pintura:9000,vidrio:900,faro:900,piloto:700,matricula:20,llanta:900,cromo:900,mate:5200,rmate:1100,rllanta:1500};
const CFG={'406':{},p208:{},expert:{pl:0x62686c},berlingo:{pl:0x34383c},caddy:{pl:0x2c2f32,k:1.9}};
for(const n in CFG){if(solo&&solo!=n)continue;let d;try{d=await io.read(dir+'/modelos'+'/'+n+'.glb')}catch(e){console.log(n,'no está',e.message);continue}
  const G={};const box=new T.Box3();const nods=new Set();
  for(const nd of d.getRoot().listNodes()){const me=nd.getMesh();if(!me)continue;let nm=nd.getName();nods.add(nm);const M=new T.Matrix4().fromArray(nd.getWorldMatrix());
    if(nm=='carga'||nm=='baca')continue;/* la carga no se ve al correr y la baca es del tuneo */if(/bajos|vano|suspension|escape|motor|correa|bateria|aceite/i.test(nm)&&nm!='bajos')continue;
    for(const p of me.listPrimitives()){const mt=p.getMaterial()?.getName()||'negro',letra=mt.startsWith('txt_'),rue=/neumatic|freno|rueda/.test(nm);if(letra)continue;if(/disco|pinza|pastilla|acero|muelle/.test(mt)&&rue)continue;
      const P=p.getAttribute('POSITION'),N=p.getAttribute('NORMAL'),K=p.getAttribute('COLOR_0'),U=p.getAttribute('TEXCOORD_0'),c=P.getCount(),pa=new Float32Array(c*3),na=new Float32Array(c*3),ca=new Float32Array(c*3),e=[],g=gr(mt),col=new T.Color(mt=='plastico'&&CFG[n].pl||COL[mt]||0x303438);
      const ua=g=='matricula'?new Float32Array(c*2):null;
      for(let i=0;i<c;i++){P.getElement(i,e);pa.set(e.slice(0,3),i*3);if(N){N.getElement(i,e);na.set(e.slice(0,3),i*3)}let a=1;if(K){K.getElement(i,e);a=e[0]}if(g=='mate')ca.set([col.r*a,col.g*a,col.b*a],i*3);else ca.set([a,a,a],i*3);if(ua&&U){U.getElement(i,e);ua.set(e.slice(0,2),i*2)}}
      const b=new T.BufferGeometry();b.setAttribute('position',new T.BufferAttribute(pa,3));b.setAttribute('normal',new T.BufferAttribute(na,3));b.setAttribute('color',new T.BufferAttribute(ca,3));if(ua)b.setAttribute('uv',new T.BufferAttribute(ua,2));b.setIndex([...p.getIndices().getArray()]);b.applyMatrix4(M);
      if(rue){// cada rueda por separado, centrada en su eje
        const nb=b.toNonIndexed(),q=nb.attributes.position,cu={};for(let i=0;i<q.count;i+=3){const x=(q.getX(i)+q.getX(i+1)+q.getX(i+2))/3,z=(q.getZ(i)+q.getZ(i+1)+q.getZ(i+2))/3;(cu[(x>0?'i':'d')+(z>0?'d':'t')]??=[]).push(i,i+1,i+2)}
        for(const k in cu){if(k!='id'&&k!='dd'&&0)continue;const r=new T.BufferGeometry();for(const at of['position','normal','color']){const s=nb.attributes[at],o=new Float32Array(cu[k].length*3);cu[k].forEach((v,j)=>o.set([s.getX(v),s.getY(v),s.getZ(v)],j*3));r.setAttribute(at,new T.BufferAttribute(o,3))}(G['r'+(k[0])+k[1]+'|'+(g=='llanta'||g=='cromo'?'llanta':'mate')]??=[]).push(r)}
      }else{b.computeBoundingBox();box.union(b.boundingBox);(G['c|'+g]??=[]).push(b.toNonIndexed())}}}
  const o=new Document(),bf=o.createBuffer(),sc=o.createScene(),ma={},no={};let tri=0;const RU={};
  for(const k of Object.keys(G)){if(k[0]!='r')continue;const w=k.split('|')[0];(RU[w]??=new T.Box3());for(const g of G[k]){g.computeBoundingBox();if(k.endsWith('mate'))RU[w].union(g.boundingBox)}}
  for(const k in G){const[nn,m]=k.split('|');let g=mergeGeometries(G[k]);let cen=null;if(nn[0]=='r'){if(nn!='rid')continue;cen=RU[nn].getCenter(new T.Vector3());g.translate(-cen.x,-cen.y,-cen.z)}
    g=mergeVertices(g,1e-4);const pres=(PRES[(nn[0]=='r'?'r':'')+m]||1000)*(nn[0]=='r'?1:CFG[n].k||1),obj=Math.min(g.index.count,pres*3);
    if(g.index.count>obj){const at=new Float32Array(g.attributes.position.count*3);at.set(g.attributes.normal.array);
      let[ix]=MeshoptSimplifier.simplifyWithAttributes(new Uint32Array(g.index.array),new Float32Array(g.attributes.position.array),3,at,3,[.25,.25,.25],null,obj,.03,[]);
      if(ix.length>obj*1.35){const w=mergeVertices((()=>{const z=new T.BufferGeometry();z.setAttribute('position',g.attributes.position);z.setIndex([...ix]);return z})(),1e-3);[ix]=MeshoptSimplifier.simplifySloppy(new Uint32Array(ix),new Float32Array(g.attributes.position.array),3,null,obj,.02)}
      const us=new Map(),vi=[];const ni=ix.map(v=>{if(!us.has(v)){us.set(v,vi.length);vi.push(v)}return us.get(v)});const h=new T.BufferGeometry();for(const a in g.attributes){const s=g.attributes[a],z=new Float32Array(vi.length*s.itemSize);vi.forEach((v,j)=>{for(let q=0;q<s.itemSize;q++)z[j*s.itemSize+q]=s.array[v*s.itemSize+q]});h.setAttribute(a,new T.BufferAttribute(z,s.itemSize))}h.setIndex([...ni]);g=h}
    tri+=g.index.count/3;ma[m]??=o.createMaterial(m);const A=(t,a,nz)=>o.createAccessor().setType(t).setArray(a).setBuffer(bf).setNormalized(!!nz);const pr=o.createPrimitive().setMaterial(ma[m]).setIndices(A('SCALAR',new Uint32Array(g.index.array)));
    pr.setAttribute('POSITION',A('VEC3',new Float32Array(g.attributes.position.array)));pr.setAttribute('NORMAL',A('VEC3',new Float32Array(g.attributes.normal.array)));pr.setAttribute('COLOR_0',A('VEC4',Uint8Array.from({length:g.attributes.color.count*4},(_,i)=>i%4==3?255:Math.round(255*Math.min(1,g.attributes.color.array[(i>>2)*3+i%4]))),true));if(g.attributes.uv)pr.setAttribute('TEXCOORD_0',A('VEC2',new Float32Array(g.attributes.uv.array)));
    const me=no[nn]??=(()=>{const x=o.createMesh(nn);sc.addChild(o.createNode(nn=='c'?'carroceria':'rueda').setMesh(x));return x})();me.addPrimitive(pr)}
  await o.transform(F.reorder({encoder:MeshoptEncoder}),F.quantize({quantizePosition:14,quantizeNormal:8,quantizeTexcoord:12}));o.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({method:EXTMeshoptCompression.EncoderMethod.FILTER});
  await io.write('modelos/'+n+'.glb',o);const c=Object.fromEntries(Object.entries(RU).map(([k,b])=>{const v=b.getCenter(new T.Vector3()),s=b.getSize(new T.Vector3());return[k,[v.x,v.y,v.z,s.y/2].map(q=>+q.toFixed(3))]}));
  console.log(n,tri|0,'tri',JSON.stringify({caja:[box.min.toArray(),box.max.toArray()].flat().map(v=>+v.toFixed(2)),ruedas:c}),[...nods].join())}
