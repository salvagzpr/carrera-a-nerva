// Intermediario MQTT local para probar la red sin salir a internet.
import {Aedes} from 'aedes';import {createServer} from 'http';import {WebSocketServer,createWebSocketStream} from 'ws';
for(const p of[9001,9002]){const a=Aedes.createBroker?await Aedes.createBroker():new Aedes();const h=createServer();new WebSocketServer({server:h,handleProtocols:()=>'mqtt'}).on('connection',w=>{const s=createWebSocketStream(w);s.on('error',()=>{});a.handle(s)});h.listen(p,()=>console.log('listo',p))}
