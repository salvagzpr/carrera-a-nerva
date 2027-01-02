# Carrera a Nerva

Normas comunes de los proyectos personales: leer antes el `CLAUDE.md` de `salvagzpr/ops` (privado). Si hay conflicto, prevalecen las de este archivo.

Juego 3D de carreras para cinco amigos, cada uno en su móvil: de cinco calles de Sevilla y La Puebla del Río a Nerva, por carreteras reales. La Puebla del Río entera, con carreras por vueltas, es otra aplicación desde el 2/1/2027: repositorio privado `salvagzpr/la-puebla`, que usa este motor.

- Publicado en: https://salvagzpr.github.io/carrera-a-nerva/
- Datos: preferencias, en el navegador de cada uno. Las marcas del contrarreloj (mote, coche, tiempo y recorrido) quedan en un intermediario público.
- Visibilidad: público, porque GitHub Pages lo necesita. Aprobado por Salvador el 31/12/2026.

## Normas propias

- Sin nombres de amigos, ni de quién es cada coche o cada calle de salida.
- Sin fotos ni retratos de nadie: los personajes son muñecos.
- Sin números de portal en el juego, el código ni los documentos.
- La música es de su autor: se reproduce con el reproductor oficial de SoundCloud. No descargar ni copiar el audio al repositorio.
- Todo gratis y sin servidor propio. Lo que llega por la red se comprueba antes de usarlo.
- **Este repositorio es también el motor de La Puebla.** Lo que se corrija aquí no le llega hasta que allí se cambie `motor.txt`. Nada de La Puebla vuelve a entrar aquí, salvo la salida de calle Gañanes.
- La fluidez va antes que la imagen: nada pesado en un solo fotograma. Véase `docs/rendimiento.md`.
- La rotonda de la Venta del Alto se conserva, con su control de policía: es un requisito.
- Conservar `LICENCIAS.md` y los créditos de Ajustes. `datos/` deriva de OpenStreetMap (ODbL), del Catastro y del IGN (CC-BY 4.0).
- Antes de publicar, pasar `docs/pruebas.md` y subir `C` en `sw.js`; si no, los móviles siguen con la versión anterior.
- Con cada versión, entrada nueva arriba de `NOVEDADES.md`.
- Tras cada cambio medianamente significativo, actualizar los `.md` y subirlos en el mismo turno.

## Índice

- `docs/pendientes.md`: punto de retorno. Leerlo primero.
- `docs/funcionamiento.md`: reglas, objetos y archivos.
- `docs/mapa.md`: de dónde salen las carreteras y cómo se reduce la escala.
- `docs/aplicaciones.md`: qué pone el motor y qué trae cada aplicación.
- `docs/luz.md`: sombras, cielo visible, reflejos y revelado.
- `docs/revelado.md`: la calidad «Ultra»: sombra de contacto, rayos de sol y barrido.
- `docs/calles.md`: calle Pizarro y salidas, a tamaño real y casa por casa.
- `docs/paisaje.md`: zonas, árboles, suelo, clima y sonido.
- `docs/texturas.md`: fotos de suelo y fachadas, hojas y coches ligeros; cómo regenerarlas.
- `docs/gente.md`: público y vecinos, y cómo añadir uno.
- `docs/siniestros.md`: golpes, muerte, reaparición y precipicios.
- `docs/presentacion.md`: los personajes que se montan en su coche.
- `docs/musica.md`: qué suena, cuándo y cómo cambiar el minuto.
- `docs/jugabilidad.md`: tráfico, policía, daños, atajos, etapas y repetición.
- `docs/policia-y-ladrones.md`: el modo de persecución, sus reglas y su código.
- `docs/tele.md`: pantalla partida y retransmisión.
- `docs/controles.md`: qué hace cada mano, la hoja de controles y el derrape.
- `docs/taller.md`: tuneo, pegatinas, puntos y por qué no hay marcas reales.
- `docs/conduccion.md`: arcade y realista, física del derrape y suelo.
- `docs/coches.md`: física y ficha de cada coche, con lo confirmado y lo aproximado.
- `docs/red.md`: partida en línea y cómo ven todos la misma carrera.
- `docs/contrarreloj.md`: reglas, duros, tabla común, sombra y retos.
- `docs/rendimiento.md`: cómo se evitan los parones.
- `docs/decisiones.md`: decisiones y descartes, con su motivo.
- `docs/aprendizajes.md`: errores resueltos.
- `docs/pruebas.md`: cómo probar y resultados.
