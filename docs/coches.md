# Coches

Física propia: dos ejes con reparto de pesos, neumáticos con deriva y círculo de rozamiento, curva de par, cambio automático, retraso del turbo, resistencia al aire, pendiente y agarre según asfalto, tierra, lluvia y neumático.

| Coche | Dicho por Salvador | Medido en el juego (0-100, punta) |
|---|---|---|
| Peugeot 406 | 2.0 HDi, 90 CV (Garaje) | 14,3 s, 175 km/h |
| Peugeot 208 | 1.0 PureTech, gasolina, 64 CV | 14,8 s, 159 km/h |
| Peugeot Expert | Combi, gasolina, 136 CV, motor RFN | 11,0 s, 179 km/h |
| Citroën Berlingo | 1.9 D atmosférico; 69 CV según Garaje | 17,1 s, 143 km/h |
| Volkswagen Caddy | 1.9 TDI; potencia sin confirmar, se usa 105 CV | 13,7 s, 165 km/h |

- **Aproximado:** desarrollos del cambio, reparto de pesos, resistencia al aire y agarre. No salen de una ficha oficial.
- **Consumo:** 22 veces el real, para que haya que repostar.
- **Caddy:** modelo de Garaje, hecho con las fotos de Salvador. Sustituye al borrador del 31/12/2026.
- `node fuente/coches.mjs CARPETA_GARAJE` aligera los modelos de Garaje a unos 20.000 triángulos, sin la carga ni la baca. Los actuales parten de la versión de Garaje del 31/12/2026 a las 09:34. **Si allí cambia un modelo, repetirlo y subir su `?v=`** en `js/coche.js` y `sw.js`.
