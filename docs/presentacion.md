# Presentación

- Antes de la primera carrera, cada personaje camina hasta su coche, se monta y arranca, en su calle de salida: unos 5 segundos por personaje. `js/cine.js` tiene los muñecos y las cámaras; `cuadroCine()` en `js/juego.js`, el orden y los tiempos.
- **Personajes (2/1/2027):** `modelos/pilotos.glb`, unos 18.000 triángulos cada uno. Cada prenda y cada parte del cuerpo es un volumen suave que se convierte en malla (`fuente/pilotos-blender.py CARPETA`, y después `node fuente/pilotos.mjs CARPETA`). Salen del mismo pelo, barba y ropa de antes: caras inventadas. Se traen después del menú; si no han llegado, salen los muñecos de volúmenes (`GENTE`, en `js/cine.js`). **Sin nombres, sin fotos y sin retratos:** la página es pública y enseña las calles de salida. Las fotos que sirvieron de referencia no están en el repositorio ni deben subirse.
- El del Berlingo va en calzoncillos porque Salvador lo pidió y dijo tener su permiso. Los logotipos de la ropa no se copian.
- **En una sala:** va por reloj, en turnos de 6 segundos, y todos ven lo mismo a la vez. Solo quien organiza puede saltarla, y se salta para todos.
- **Ajustes:** la primera vez (por defecto), siempre o nunca. No sale en etapas sueltas a partir de la segunda, ni al entrar tarde.
- Suena Intertidal, como en la portada.
- Los coches no abren las puertas: la cámara cambia de lado mientras el personaje entra.
- Prueba: `python3 pruebas/cine.py`.
