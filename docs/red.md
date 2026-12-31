# Partida en línea

- **Encuentro:** los móviles publican en dos intermediarios MQTT públicos y gratuitos a la vez (EMQX y HiveMQ), en un tema con el código de la sala. Si uno falla, sigue el otro.
- **Conexión directa:** después se intenta WebRTC entre cada pareja. Si la red del móvil no lo permite, se sigue por el intermediario.
- **Quién manda en qué:** cada móvil decide su propio coche, sus golpes y sus puntos. Organiza quien lleva más tiempo en la sala; si se va, pasa al siguiente.
- **Mismo wifi, lo recomendado:** los móviles se hablan directamente, sin salir a internet. Internet solo hace falta para encontrarse. Algunos rúteres aíslan los aparatos entre sí (redes de invitados); entonces se sigue por el intermediario, con más retardo.
- **Bluetooth, descartado:** más lento, y una página web no puede unir cinco móviles con él.
- **Posiciones:** 30 por segundo si todos están conectados directamente; si no, 13. Se dibujan con el retraso justo que pide cada conexión, de 55 a 240 ms (antes, 130 fijos).
- **Siniestro:** quien se mata lo avisa en la bandera 32 del mensaje de posición, y los demás lo ven.
- **Semilla:** gatos, policías y cajas salen igual en todos.
- **Cortes:** reconexión sola. Se puede entrar con la carrera empezada.
- **Privacidad:** viajan el coche elegido y la posición en el juego. Son servidores públicos: quien acierte el código puede entrar o mirar.
- **Comprobado el 31/12/2026** en la página publicada, con los dos intermediarios reales y conexión directa entre dos ventanas del mismo ordenador. Falta entre redes distintas.
- **Trampas:** no se controlan. Es un juego entre amigos.
