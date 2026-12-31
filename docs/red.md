# Partida en línea

- **Encuentro:** los móviles publican en dos intermediarios MQTT públicos y gratuitos a la vez (EMQX y HiveMQ), en un tema con el código de la sala. Si uno falla, sigue el otro.
- **Conexión directa:** después se intenta WebRTC entre cada pareja. Si la red del móvil no lo permite, se sigue por el intermediario.
- **Quién manda en qué:** cada móvil decide su propio coche, sus golpes y sus puntos. Organiza quien lleva más tiempo en la sala; si se va, pasa al siguiente.
- **Posiciones:** 13 por segundo, dibujadas con 130 ms de retraso para que no den tirones.
- **Semilla:** enanos, policías y cajas salen igual en todos.
- **Cortes:** reconexión sola. Se puede entrar con la carrera empezada.
- **Privacidad:** viajan apodo, coche y posición del juego. Son servidores públicos: quien acierte el código puede entrar o mirar.
- **Comprobado el 31/12/2026** en la página publicada, con los dos intermediarios reales y conexión directa entre dos ventanas del mismo ordenador. Falta entre redes distintas.
- **Trampas:** no se controlan. Es un juego entre amigos.
