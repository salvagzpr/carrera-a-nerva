# Policía y ladrones

Pedido por Salvador el 1/1/2027. Uno es policía y va a por los demás; a quien pilla, queda eliminado, y sigue con el siguiente. Tres minutos.

## Reglas

- **Dónde:** el casco de Nerva (radio de 470 m) o el de La Puebla (480 m), según el mapa puesto. Todas las calles abiertas: en La Puebla se quitan las talanqueras del circuito (`calles()`).
- **Pillar:** hay que aguantar pegado al coche hasta llenar una barra: a menos de 5,5 m de parachoques a parachoques, 3,5 segundos seguidos. Dándole va algo más deprisa; si se escapa, se vacía poco a poco (`aprieta()`, con `PEGADO`, `AGUANTA` y `VACIA`). La primera versión pillaba nada más tocar, y Salvador la vio muy falsa. La barra que cuenta es la del móvil del policía, que avisa a los demás (`caza`) y lo repite hasta que el coche pillado lo confirma (bandera 64 del mensaje de posición).
- **Eliminado:** su coche desaparece a los 1,6 s y pasa a mirar. Empieza por la policía y cambia de coche con un botón.
- **Final:** todos pillados, tres minutos, o el policía se va. Contra la máquina, también cuando te pillan.
- **Policía:** por turnos, al azar entre quienes no lo hayan sido; quien organiza puede fijar a uno. Contra la máquina se elige el papel en la portada.
- **Sin** cajas, gasolina, gatos, tráfico ni puntos. Siguen los saltos y las placas de turbo.

## Lo que se ha añadido para que funcione

No lo pidió Salvador: si no gusta, se cambia.

- **Salirse de la zona:** ocho segundos para volver; si no, eliminado. Sin esto, bastaba con tirar recto por la carretera.
- **La policía corre un 10 % más** (`VENTAJA`) y todos llevan los motores igualados. Con la misma velocidad no alcanzaría nunca a quien va recto.
- **La policía ve** una flecha con el más cercano y a cuánto está. Los demás la ven en el mapa pequeño, en rojo y azul, y oyen la sirena según lo cerca que esté.
- **Salidas** a entre 150 y 290 m de la policía por calle, si hay sitio, y separadas entre sí (`sitios()`). Las decide la semilla.

## Código

- `js/caza.js`: zona, calles, salidas, contacto y caminos de los coches de la máquina. Sin pantalla.
- `js/juego.js`, apartado «Policía y ladrones»: reglas, avisos, final y cámara del eliminado. `op.caza` es el modo, `op.pol` quién persigue y `op.quien` el fijado en la sala.
- **La máquina:** la policía va por el camino más corto hacia el más cercano. Quien huye busca el cruce más lejano al que llega antes que ella, y evita los callejones. Si no cabe el giro, maniobra marcha atrás.
- Cuatro calles de Nerva están cortadas por un edificio (Acije, Trajano, Séneca y León): la máquina no va por ellas y nadie sale ahí.

## Pruebas

- `node pruebas/caza.mjs nerva` y `puebla`: calles unidas, 300 repartos de salidas, contacto y 600 caminos.
- `python3 pruebas/caza.py nerva 8`: rondas enteras contra la máquina, con piloto automático.
- `python3 pruebas/sala-caza.py`: tres ventanas en una sala, con tres rondas. `python3 pruebas/tele-caza.py`: con la tele.
