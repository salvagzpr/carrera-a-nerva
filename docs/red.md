# Partida en línea

- **Encuentro:** los móviles publican en dos intermediarios MQTT públicos y gratuitos a la vez (EMQX y HiveMQ), en un tema con el código de la sala. Si uno falla, sigue el otro.
- **Conexión directa:** después se intenta WebRTC entre cada pareja. Si la red no lo permite, se sigue por los intermediarios: las posiciones van por los dos y vale la que llegue antes.
- **Retardo por internet, medido desde casa de Salvador el 1/1/2027:** unos 58 ms por EMQX y 51 por HiveMQ, ida y vuelta al intermediario.
- **Quién manda en qué:** cada móvil decide su propio coche y sus puntos. Organiza quien lleva más tiempo en la sala; si se va, pasa al siguiente.
- **Semilla:** gatos, policías y cajas salen igual en todos.
- **Cortes:** reconexión sola. Se puede entrar con la carrera empezada.
- **Privacidad:** viajan el coche elegido, sus pegatinas y la posición en el juego. Son servidores públicos: quien acierte el código puede entrar o mirar.
- **Trampas:** no se controlan. Es un juego entre amigos.

## Todos ven la misma carrera

Hasta la v28 cada móvil dibujaba a los demás con retraso: lo que tardaba el mensaje más un margen de 55 a 240 ms. A 100 km/h eran de 3 a 9 metros: los dos se veían el uno al otro más atrás de donde estaban. Desde la v29:

1. **Relojes:** cada pareja mide cuánto se llevan con idas y vueltas (`rq` y `rr`); vale la más rápida de los últimos 40 s (`Reloj`, en `js/rival.js`).
2. **Cada posición dice cuándo se tomó**, con la velocidad y la aceleración reales del coche.
3. **Quien la recibe la adelanta** hasta el instante actual (`Lejano`). Lo que se hubiera fallado se corrige en una décima, sin saltos.
4. **La salida** se da en un instante del reloj de quien organiza, traducido al de cada uno.

Error al ver al otro, simulado: de 1,1 a 3,1 m antes, y de 0,01 a 0,19 m ahora. Con dos ventanas del juego de verdad: 2 o 3 cm.

## Choques entre jugadores

- Cada móvil calcula su golpe y avisa al otro con el empujón que le toca (`cho`). Si el otro también lo ha visto, no cuenta dos veces. Antes, si en una pantalla no se tocaban, solo lo notaba uno.
- No se choca con quien acaba de reaparecer ni con quien lleva más de 1,2 s sin dar señal.

## En la sala

- Cada jugador lleva al lado sus milisegundos y si va en directo o por internet. **Por internet en el mismo wifi** quiere decir que el rúter aísla los aparatos (redes de invitados).
- Si alguien tiene otra versión, se avisa: `PROTO` en `js/juego.js` sube cuando cambian los mensajes.

## Minimapa

Quien está fuera del recuadro sale como una flecha en el borde. Antes era un punto, y parecía que estaba ahí.

## Pruebas

- `node pruebas/rival.mjs`: error con tres redes simuladas.
- `python3 pruebas/juntos.py [retardo] [sinrtc]`: dos móviles, misma carrera y choques.
- `python3 pruebas/red.py`: sala completa, cortes y entrada tardía.
- **Sin probar con varios móviles reales desde el cambio.**
