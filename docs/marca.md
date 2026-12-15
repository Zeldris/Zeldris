# Marca del perfil: hoja de estilos

Este repo es el escaparate de GitHub de Galivelop (el README del perfil de Zeldris). Su marca **hereda el núcleo
común** de la hoja del Portal y añade reglas propias, porque sus necesidades son otras: un README se mira unos
segundos, no se trabaja en él.

- Base: [`docs/marca.md` del Portal Galivelop](https://github.com/Zeldris/Portal-Galivelop/blob/main/docs/marca.md)
  (núcleo común y línea de taller).
- Cuando una regla de esta hoja choca con la base, **manda esta hoja**, solo dentro de este repo.
- Las imágenes salen de [`tools/generar_assets.py`](../tools/generar_assets.py); cualquier cambio de marca se hace
  allí y se regeneran, nunca a mano en el SVG.

## Lo que se hereda tal cual

- **Monograma GV** y **filete** de 1-2 px.
- **Color:** celeste `#1aa6df`, celeste hondo `#0072a8`, tinta `#13212b` y alga; contraste AA (sobre el celeste
  hondo, texto blanco). Sin degradados, resplandores ni desenfoques.
- **Letra:** Big Shoulders Display en títulos, Literata en frases y JetBrains Mono en datos, incrustadas en cada SVG.
- **Forma:** chaflán (10 px en botones y chips, 14 px en fichas, 28 px en bloques grandes); nunca esquinas
  redondeadas; líneas antes que sombras.
- **Carta náutica:** papel con retícula de 24 px y el celeste en bloques planos con isobatas en blanco.
- **Tono:** sin prometer lo que no existe.

## Reglas propias del perfil

1. **Galivelop primero, el taller después.** El perfil abre con la empresa (galivelop.com) y el taller va en segundo
   plano, pero siempre visible y enlazado.
2. **Funciona sin desplegar nada.** Lo esencial está abierto; el detalle va en `<details>`.
3. **Móvil de primera.** Cada imagen ancha tiene su versión de 600 px para pantallas estrechas (`<picture>` con
   `max-width: 600px`), con textos legibles a ~360 px.
4. **Claro y oscuro.** Cada imagen tiene versión para los dos temas de GitHub (`prefers-color-scheme`).
5. **Sin badges de terceros.** Nada de shields.io ni contadores externos: todo lo gráfico sale de nuestro generador.
6. **Los enlaces llevan fuera.** En el README del perfil GitHub no salta a anclas internas: los botones apuntan a
   páginas reales (galivelop.com, el Portal), no a `#secciones`.

## Movimiento

Aquí **sí se permite movimiento propio** (en la base del Portal, regla 9, no), con estas condiciones:

1. **Pocas piezas:** como mucho una animación continua (que se repite) y dos que se reproducen **una sola vez** al
   cargar y se quedan quietas.
2. **Lento y suave:** las continuas, con ciclos de 15 s o más, ida y vuelta con aceleración suave; las de una vez,
   en pocos segundos y con la curva de la marca. Nada de parpadeos, saltos, giros ni texto que aparezca letra a letra.
3. **Solo en lo decorativo o en lo que cuenta algo verdadero** (un rumbo, un avance real). El texto, el logo y los
   datos no se mueven, y ninguna información aparece solo durante la animación.
4. **Reducir movimiento:** cada SVG animado lleva `@media (prefers-reduced-motion: reduce)` y se queda quieto.
5. **El reposo es la imagen final:** sin animación (o con reducir movimiento) se ve el estado final completo.
6. **Solo CSS dentro del SVG** (sin JavaScript, que GitHub no ejecuta), y sin aumentar de forma notable el peso
   del archivo.
7. **Nuestro idioma, no el de las plantillas:** nada de los efectos de los generadores de perfiles (texto
   tecleado, serpiente de contribuciones, olas o degradados). Cada movimiento se traduce a la carta náutica.

### Piezas animadas

| Pieza | Qué se mueve | Cómo |
| --- | --- | --- |
| Banner (escritorio y móvil, claro y oscuro) | Isobatas del bloque celeste (continua) | Dos capas en sentidos opuestos, desplazamiento de ±36 × ±10 unidades, 18 s y 26 s, ida y vuelta |
| Banner | La derrota (una vez) | Línea discontinua de A Coruña a galivelop.com, con hitos en cada cambio de rumbo; se traza en 3,6 s y aparece el rombo de llegada |
| «Coming soon» (`coming-soon-*.svg`) | Las balizas (una vez) | Un canal por proyecto con una baliza por fase; el barco avanza hasta la última fase hecha (0,5 s por fase) y rellena las balizas que pasa |
