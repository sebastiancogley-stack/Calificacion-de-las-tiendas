# Reseñas Google · Decathlon Uruguay

Dashboard para ver las reseñas de Google Maps de cada tienda Decathlon de Uruguay:
elegís la tienda y el período y muestra la nota, la cantidad de reseñas, las fortalezas,
los puntos a mejorar y cuántas reseñas nombran a cada colaborador.

Se abre con GitHub Pages (`index.html`), sin servidor ni claves.

## Botón «Actualizar» (reseñas nuevas al momento)

El botón usa Apify (plan gratuito, sin tarjeta, USD 5 de crédito por mes) con el actor
`compass/google-maps-reviews-scraper`, y trae las reseñas nuevas de las 4 tiendas con fecha y hora exactas.
La primera vez pide el token personal de Apify (console.apify.com → Settings → API & Integrations),
que queda guardado solo en ese navegador. Las reseñas nuevas se guardan en el navegador y se suman a las del repo;
las marcadas «Nueva» son las de la última actualización.

## Cómo se cargó el historial

Las reseñas las lee Claude desde Google Maps con el navegador cuando se lo pedís
(por ejemplo: «actualizá las reseñas de Tres Cruces de diciembre»):

1. Abre la ficha de la tienda en Google Maps, pestaña Reseñas, orden «Más recientes».
2. Va bajando la lista y guarda cada reseña (`tools/scraper.js`); para historiales largos borra del DOM
   las ya leídas para que la página no se haga lenta.
3. Une el resultado en `data/resenas.json` con `tools/armar.py <tienda> <raw.json> <fecha_iso> [nota] [total]`.
   Dentro de cada tramo de Google («hace 2 años») las fechas se reparten según el orden de la lista.
4. Sube los cambios al repo.

## Estado del historial

- Tres Cruces, Punta Carretas y Punta del Este: todas las reseñas.
- Car One: reseñas desde dic-2023 (2.758 de 6.156). Google limita la velocidad de carga después de
  unas miles de reseñas; las de nov-2021 a dic-2023 se completan en otra pasada
  (lo ya leído está en `data/crudo/hist_co.json`).

Google Maps muestra fechas relativas («hace 2 semanas»), así que las fechas son aproximadas:
cuanto más seguido se actualiza, más precisas quedan.

## Archivos

- `index.html` — el dashboard.
- `data/resenas.json` — reseñas: `t` tienda, `a` autor, `e` estrellas, `f` fecha aproximada, `r` fecha relativa original, `x` texto, `s` respondida.
- `data/colaboradores.json` — alias de nombres (Braian/Brayan → Brian, Joaco → Joaquín…) y palabras a excluir.
  Si alguien aparece mal escrito o un nombre no es un colaborador, se corrige acá.
- `tools/` — scraper y script para unir datos.

## Señales a revisar

Panel que marca reseñas con patrones poco habituales (no prueba que sean falsas):
- texto casi igual a otras reseñas del mismo mes (distintos autores)
- 5 o más reseñas que nombran al mismo colaborador el mismo día
- el autor se llama igual que el colaborador que nombra
- el mismo autor con más de una reseña en la tienda
- cuenta de Google con una sola reseña (solo en reseñas traídas con Actualizar)
- texto sin sentido o que es solo el nombre del colaborador

Cada señal suma puntos: 25+ es leve, 50+ es fuerte. Se puede filtrar la lista por señal.
