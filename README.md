# Reseñas Google · Decathlon Uruguay

Dashboard para ver las reseñas de Google Maps de cada tienda Decathlon de Uruguay:
elegís la tienda y el período y muestra la nota, la cantidad de reseñas, las fortalezas,
los puntos a mejorar y cuántas reseñas nombran a cada colaborador.

Se abre con GitHub Pages (`index.html`), sin servidor ni claves.

## Cómo se actualizan los datos

Las reseñas las lee Claude desde Google Maps con el navegador cuando se lo pedís
(por ejemplo: «actualizá las reseñas de Tres Cruces de diciembre»):

1. Abre la ficha de la tienda en Google Maps, pestaña Reseñas, orden «Más recientes».
2. Corre `tools/scraper.js` en la página (carga hasta el límite de meses y devuelve un JSON compacto).
3. Une el resultado en `data/resenas.json` con `tools/armar.py <tienda> <raw.json> <fecha_iso> [nota] [total]`.
   Las reseñas que ya estaban conservan su fecha (es más precisa).
4. Sube los cambios al repo.

Google Maps muestra fechas relativas («hace 2 semanas»), así que las fechas son aproximadas:
cuanto más seguido se actualiza, más precisas quedan.

## Archivos

- `index.html` — el dashboard.
- `data/resenas.json` — reseñas: `t` tienda, `a` autor, `e` estrellas, `f` fecha aproximada, `r` fecha relativa original, `x` texto, `s` respondida.
- `data/colaboradores.json` — alias de nombres (Braian/Brayan → Brian, Joaco → Joaquín…) y palabras a excluir.
  Si alguien aparece mal escrito o un nombre no es un colaborador, se corrige acá.
- `tools/` — scraper y script para unir datos.
