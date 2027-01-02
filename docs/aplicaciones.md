# Dos aplicaciones, un motor

Decidido por Salvador el 1/1/2027; separadas del todo el 2/1/2027.

- **Carrera a Nerva** (este repositorio, público): para los amigos, y motor común.
- **La Puebla** (`salvagzpr/la-puebla`, privado): la que se quiere vender. Después, Coria del Río.

## Qué trae cada aplicación

`js/edicion.js` dice cuál es: nombre, título, mapa, datos, canal de las salas y principio de lo que guarda en el móvil. Aquí va la de Nerva; cada aplicación pone la suya encima.

- **`APP.mapa` es `'nerva'`:** carretera, con etapas, gasolina, tráfico y contrarreloj.
- **Cualquier otro nombre:** un pueblo a tamaño real, con circuitos. El motor pide entonces tres archivos que aquí no están, y solo entonces:
  - `js/pueblo.js`: casas, calles, farolas, señales y quitamiedos de ese pueblo.
  - `js/muros.js`: paredes con foto y piezas de fachada.
  - `js/lugares-pueblo.js`: los edificios que se reconocen.

En el motor no queda ningún nombre de calle ni coordenada de La Puebla, salvo la salida de calle Gañanes, que es de la carrera a Nerva.

## Normas

- El motor se corrige aquí, se prueba aquí y después se sube la versión en `motor.txt` de la otra.
- No quitar del motor lo que aquí parezca sin uso (circuitos, suelo con ortofoto, `js/luz.js`) sin mirar antes si lo usan los pueblos: `PUEBLO_` y `M.pueblo`.
- Dos aplicaciones no coinciden en una sala: cada una tiene su canal. Si pasara, el juego se sale y avisa.
