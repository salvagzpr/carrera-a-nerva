# Contrarreloj

Pedido por Salvador el 1/1/2027: individual, de La Puebla a Nerva, para retarse cada uno desde su casa.

## Reglas

- Sale de la calle Gañanes. Dos caminos: **por la Venta del Alto** (92 km, con tráfico y 146 duros) o **por Berrocal** (110 km, sin tráfico y 182 duros). Se elige en la portada, pero se puede ir por donde se quiera.
- El piloto automático tarda casi lo mismo por los dos: unos 505 y 490 segundos hasta entrar en Nerva. El atajo de cada uno está en los saltos y placas de turbo.
- Igual para todos: mismo tráfico, mismos duros (semilla fija) y motores igualados. Sin cajas ni gasolina.
- **Duros:** monedas de cinco duros, las del agujero, en filas de cuatro.
- **Golpes:** cuenta cada golpe de más de 12 km/h, con 1,2 s entre uno y otro. El siniestro total suma uno más.

## Clasificación y premios

- Tres tablas: tiempo, duros y golpes. La **general** suma 10, 7, 5, 3, 2 y 1 puntos por el puesto en cada una: quien corre mucho no gana si va dándose con todo.
- De cada jugador se guarda su mejor marca en cada tabla.
- **Medallas** (`MED` en `js/crono.js`): tiempo 6:45, 7:30 y 8:30; duros 90, 70 y 45 %; golpes 0, 3 y 8. **Provisionales:** ajustarlas cuando haya marcas de verdad.

## Sombra y retos

- Se corre contra la sombra de alguien de la tabla: se toca su nombre. En pantalla sale la diferencia en segundos.
- **Retar** manda un enlace con las marcas y el recorrido dentro: no depende de ningún servidor. Ocupa unas 1.400 letras.
- El recorrido va a un punto por segundo, en cuartos de metro, comprimido.

## Tabla común

- Mientras no haya servidor propio, cada móvil deja sus marcas **retenidas** en los intermediarios públicos de las salas. Comprobado el 1/1/2027: HiveMQ las guarda; EMQX no.
- Si se borran, las repone cualquier móvil que las tuviera.
- **Es pública y sin control:** quien quiera puede leerla o meter marcas falsas. Se firma con un mote. `CR.borra()` quita las propias.
- Cuando exista el servidor de la edición de venta, pasa a él: la parte del servidor ya está hecha.

## Código

- `js/crono.js`: reglas, duros, tabla, sombra y enlaces. Cambiar `SEM` cambia tráfico y duros: hay que subir también `TEMA`, o se mezclan marcas que no se pueden comparar.
- `ponRuta()` en `js/mapa.js`: guía por Berrocal como si la N-433 estuviera cortada. No cierra nada.
- Saltos y placas de Berrocal: `node fuente/atajos.mjs --berrocal`, que no toca los anteriores.
- Prueba: `python3 pruebas/crono.py`.
