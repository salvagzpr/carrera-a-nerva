// Qué aplicación es esta. El motor es común: cada aplicación lleva su mapa y este archivo.
/** 0: la de los amigos, con todo abierto. 1: la de venta, donde los paquetes de pegatinas se abren con los puntos ganados. */
export const VENTA=0;
/** mapa: 'nerva' o el nombre de un pueblo, que trae además js/pueblo.js, js/muros.js y lo suyo. datos: mapa, relieve y saltos. red: canal de las salas, para que dos aplicaciones no se mezclen. */
export const APP={id:'nerva',mapa:'nerva',nom:'Carrera a Nerva',titulo:'CARRERA A NERVA',red:'carreranerva',datos:['datos/mapa.json?v=7','datos/suelo.bin?v=7','datos/atajos.json?v=8']};
/** Principio de lo que guarda en el móvil. */
export const GUARDA='nerva-';
