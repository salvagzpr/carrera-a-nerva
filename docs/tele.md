# Televisión

La tele es un navegador más que entra en la sala como espectador (`?tele`, o el botón «Tele»). No es piloto ni organiza.

- **Pantalla partida:** hasta cuatro coches. Los móviles dejan de dibujar y quedan de mando; cada uno sigue calculando su coche y manda su posición 25 veces por segundo. Por eso no hay retardo en los mandos, solo en la imagen de la tele.
- **Retransmisión:** el realizador (`js/tele.js`) elige coche y plano: carretera, helicóptero, rueda, morro o lateral. Prefiere peleas a menos de 90 m, persecuciones y llegadas.
- **Alternar:** botón de la tele, intro o flechas del mando, o la pausa de cualquier móvil.
- **Varias vistas:** `MU.focos()` carga el mundo alrededor de cada coche y `MU.veLejos()` elige el horizonte de cada vista.
- **Sin probar en una tele real.** El navegador de algunas teles puede no dar para el 3D: usar un ordenador por HDMI. La otra opción es duplicar la pantalla del móvil.
- Prueba: `python3 pruebas/tele.py`.
