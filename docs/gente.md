# La gente

`js/gente.js` y `modelos/gente.glb`, desde la versión 34. Antes eran todos el mismo muñeco, con la ropa y la piel del mismo color.

- **Doce vecinos inventados**, hechos con Blender: quien salta, quien aplaude, quien graba con el móvil, la señora del abanico en su silla de enea, el del campero, el que va con la bolsa. No se parecen a nadie.
- **Dónde salen:** detrás de las talanqueras, en la meta, en la Venta y por las aceras. En los pueblos, también pegados a las casas de las calles de carrera: unos 1.900 en Coria y 1.500 en La Puebla.
- **Cuánto cuestan:** cada zona es una sola malla, así que un grupo entero es un dibujo. En el móvil, 800 triángulos por persona; en ordenador y tele, 1.800. Solo existen los que están a menos de 270 m.
- **Cómo se mueven:** lo hace la tarjeta gráfica con el atributo `gm` (cuánto, a qué compás y a qué altura queda cada punto). En el canal de transparencia del modelo va cuánto se mueve cada uno.
- **No chocan:** están detrás de algo o pegados a la pared. Un coche que se sube a la acera puede atravesar a alguno.

## Cambiar o añadir alguno

1. En `fuente/gente-blender.py`, la lista `V`: postura de brazos y piernas, pelo, ropa y lo que lleva. Cada uno es una línea.
2. `python3 fuente/gente-blender.py CARPETA` y `node fuente/gente.mjs CARPETA`. Los mismos dos con `ligero` detrás, para el móvil.
3. Subir `?v=` en `js/gente.js` y en `sw.js`.

Nada de retratos: ni amigos, ni vecinos reales, ni famosos. Para un encargo con una persona de verdad, primero su permiso por escrito.
