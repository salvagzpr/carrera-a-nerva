# Coches

Física propia: dos ejes con reparto de pesos, neumáticos con deriva y círculo de rozamiento, curva de par, cambio automático, retraso del turbo, resistencia al aire, pendiente y agarre según asfalto, tierra, lluvia y neumático.

| Coche | Dicho por Salvador | Medido en el juego (0-100, punta) |
|---|---|---|
| Peugeot 406 | 2.0 HDi, 90 CV (Garaje) | 13,6 s, 175 km/h |
| Peugeot 208 | 1.0 PureTech, gasolina, 64 CV | 15,0 s, 159 km/h |
| Peugeot Expert | Combi, gasolina, 136 CV, motor RFN | 11,1 s, 179 km/h |
| Citroën Berlingo | 1.9 D atmosférico; 69 CV según Garaje | 18,0 s, 143 km/h |
| Volkswagen Caddy | 1.9 TDI, 105 CV (confirmado el 31/12/2026) | 13,1 s, 165 km/h |

- **Aproximado:** desarrollos del cambio, reparto de pesos, resistencia al aire y agarre. No salen de una ficha oficial.
- El 0-100 es de la tercera versión (`node pruebas/fisica.mjs`); las puntas son de la segunda y no se han vuelto a medir.
- **Tráfico y aparcados:** los cinco modelos en dos finuras. De cerca, `modelos/trafico-fino.glb`, de 10.000 a 13.000 triángulos; de lejos y para la sombra, `modelos/trafico.glb`, unos 1.900. Cuál toca lo decide `js/vista.js` en cada imagen, también en el móvil (con la imagen en «Baja», solo la ligera).
- **Las dos llevan la sombra de los rincones horneada en Blender** (`pip install bpy`; no hace falta instalar el programa). La fina: `node fuente/trafico-saca.mjs CARPETA`, `python3 fuente/trafico-blender.py CARPETA` y `node fuente/trafico.mjs CARPETA`. Si Blender se cierra de golpe, pasarle los coches de uno en uno. La del móvil parte de la de la versión 33 y solo se le añaden sombras (`fuente/trafico-ligero.py`): aligerarla en Blender la dejaba rota.
- **Qué hace Blender con la fina:** quita lo que no se ve, aligera, devuelve a cada pieza el brillo del original, cambia la puerta abollada del 208 por una lisa con su junta, pone rojos sus pilotos y saca las lunas un dedo para que no asomen los forros.
- **Caddy:** al elegirla, la salida cambia sola a San Juan de la Salle; se puede cambiar.
- **Nombres:** Follovolumen (406), BluWheels (208), Tomato (Expert), BerDingo (Berlingo) y Maleducaddy (Caddy). Son los de Salvador y sus amigos. El piloto se llama como su coche: no se escribe apodo.
- **Consumo:** 13 veces el real (antes, 22: se acababa demasiado pronto).
- **Sonido (`js/motor.js`):** calculado en el momento, no grabado: explosión por cilindro, escape, golpeteo del diésel, admisión y turbo. La ficha de cada motor está en `VOZ`. Medido, no oído. Se inspira en modelos publicados de síntesis de motores; el código es propio.
- **Caddy:** modelo de Garaje, hecho con las fotos de Salvador. Sustituye al borrador del 31/12/2026.
- `node fuente/coches.mjs CARPETA_GARAJE` aligera los modelos de Garaje a unos 20.000 triángulos, sin la carga ni la baca. Los actuales parten de la versión de Garaje del 31/12/2026 a las 09:34. **Si allí cambia un modelo, repetirlo y subir su `?v=`** en `js/coche.js` y `sw.js`.
