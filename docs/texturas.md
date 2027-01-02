# Texturas

- **Suelos y fachadas:** doce fotos de 512 px en capas (`texturas/suelos.webp`) y su relieve (`relieve.webp`). Todas tienen la misma luminosidad media: el tono lo pone cada material, así una foto sirve para varios suelos.
- **Orden de las capas:** hierba con hojas, tierra, barro seco, roca, tierra con piedras, camino, césped, acera, adoquín, asfalto, enfoscado y ladrillo. Si cambia, cambia también en `js/texturas.js`.
- **Hojas (`hojas.webp`):** ramas de foto, una por especie.
- **En el móvil** se hace una sola lectura de la foto donde el ordenador hace dos, para gastar menos.
- **Regenerar:** `python3 fuente/texturas.py CARPETA_TEXTURAS CARPETA_EZTREE texturas`, y subir su `?v=` en `js/texturas.js` y `sw.js`.
- Las texturas de EZ-Tree vienen en el paquete de npm; en el repositorio clonado son solo punteros.
