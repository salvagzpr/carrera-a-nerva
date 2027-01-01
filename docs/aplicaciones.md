# Dos aplicaciones, un motor

Decidido por Salvador el 1/1/2027.

- **Carrera a Nerva** (este repositorio, público): para los amigos, y banco de pruebas. Conserva los dos mapas.
- **La Puebla** (repositorio privado): la que se quiere vender, con código de acceso. Después, Coria del Río.

## Cómo se hace

`node fuente/aplica.mjs puebla <carpeta> [--venta]` monta una aplicación aparte con un solo mapa: cambia nombre, icono del móvil, canal de las salas y lo que se guarda en el móvil, y deja fuera los datos del otro mapa.

- Lo que distingue a una aplicación de otra está en `js/edicion.js` (`APP`, `GUARDA`, `VENTA`).
- **Nunca se corrige nada en la aplicación montada:** se corrige aquí y se vuelve a montar.
- El nombre «La Puebla a fondo» es provisional.

## Otro municipio

Una entrada más en `APPS` (`fuente/aplica.mjs`) y sus datos. Falta que el motor deje de dar por hecho que el segundo mapa es La Puebla: `MAPA_=='puebla'` sale en `mapa.js`, `mundo.js`, `paisaje.js` y `lugares.js`.
