# Pruebas

Preparación: `npm i three@0.188.0 meshoptimizer aedes ws`, Playwright para Python y Chrome. Servir la carpeta con `python3 -m http.server 8124`.

- `node pruebas/geometria.mjs`: las cuatro rutas llegan, sin casas en medio, y con gasolinera cada 2,8 km como mucho.
- `python3 pruebas/carrera.py`: cinco carreras completas con piloto automático, una por coche.
- `python3 pruebas/actualiza.py`: al publicar otra versión, el juego se pone al día antes del menú; sin red, abre con la guardada.
- `python3 pruebas/tele.py`: tele y dos móviles, con las dos vistas.
- `node pruebas/intermediario.mjs` y `python3 pruebas/red.py` (también con `sinrtc`): sala, salida, objetos, corte de red, entrada tardía, abandono de quien organiza y mensajes basura.

Resultado del 31/12/2026: todas superadas. El piloto automático, que es prudente, tarda entre 7,6 y 8,7 minutos.

Sin probar: móviles reales, tele real, iPhone, inclinación, mando de consola y el sonido de oído.
