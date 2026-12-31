# Rendimiento

- El mundo se carga por parcelas de 128 m, y cada una por pasos (suelo, asfalto en dos mitades, casas, árboles) con unos 3,5 ms por fotograma.
- Las figuras repetidas se dibujan de una vez por tipo.
- Todo se dibuja una vez antes de empezar, para que nada se prepare a mitad de carrera.
- Si el fotograma medio pasa de 25 ms, baja primero la nitidez y luego la distancia.
- En pantallas táctiles, los árboles no hacen sombra.
- La pantalla no se apaga durante la carrera, si el navegador lo admite.
- Medido sin tarjeta gráfica, en un ordenador: simulación, 0,2 a 0,5 ms por fotograma; carga del mundo, 0,4 ms o menos en el 95 % y 19 ms en el peor paso, entrando en Nerva. **Falta medir en móviles de verdad.**
