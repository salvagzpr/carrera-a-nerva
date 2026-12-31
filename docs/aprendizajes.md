# Aprendizajes

- La primera vez que se dibuja un material o una textura, la tarjeta gráfica puede pararse medio segundo. `calienta()` lo dibuja todo una vez en la pantalla de carga; `ren.compile` no basta.
- Un mensaje MQTT puede llegar partido en varias tramas de WebSocket. Hay que acumular antes de leer.
- `COCHES['__proto__']` existe en JavaScript: lo que llega de fuera se comprueba con `Object.hasOwn`.
- La cuenta atrás no puede depender de lo que tarde cada móvil en cargar: se fija un instante de salida al recibir la orden.
- Las gasolineras se miden a lo largo de cada ruta, no en línea recta: a veces la próxima estaba en la carretera de al lado.
- Los tramos cortos dentro de una glorieta hay que engancharlos al anillo; si no, la carretera se corta.
- Repostando, el freno no debe meter la marcha atrás.
- Subir la agresividad en curva del piloto automático empeora a los rivales: con 0,78 la Expert iba fuera del asfalto el 30 % del tiempo. Para igualar la carrera se cambia su ritmo (`f.k`).
- La caché guardada servía la versión vieja en la primera visita tras publicar, y en una sala podían mezclarse versiones. Ahora el arranque pregunta por `sw.js` y recarga antes del menú. Por eso hay que subir siempre `C` en `sw.js` y el `?v=` de `juego.js`.
- Con la pantalla del ordenador apagada, Chrome dibuja un fotograma por segundo: las medidas de fluidez no valen; medir cada dibujo con `readPixels`.
- El aviso de versión nueva (`controllerchange`) puede llegar antes de que el arranque lo espere: se apunta con una variable desde el primer momento.
- Tras regenerar el mapa: `node fuente/atajos.mjs`, `node pruebas/geometria.mjs`, `python3 pruebas/carrera.py` y subir los `?v=` de `datos/`.
- Al subir por la web de GitHub, comprobar que han entrado los archivos antes de confirmar: el selector cambia y un envío vacío no avisa.
- `node --check` no detecta nombres repetidos en un `.js` con `import`: hay que copiarlo como `.mjs`.
- Una prueba que compara con NaN dice «bien» sin comprobar nada: mirar antes que la física da números.
- No editar la carpeta mientras corren las pruebas: probar sobre una copia.
- El sombreado de las fachadas lee la franja por su número: usa `F0`, no un número escrito a mano.
