# Soporte impreso para la pantalla de telemetría

Soporte con abrazadera a un tubo redondo para la pantalla HDMI de 7″ de la moto. Son cuatro piezas impresas y tornillería M5, más una barra de prueba que se imprime primero. Solo pide un tubo de 25.4 mm (1″) o de 22.2 mm (7/8″).

**Estado (2026-12-17): diseñado, revisado y modelado en Fusion para la pantalla Newhaven, que ya es la elegida. Nada se ha impreso ni medido.** Todas las cifras de este documento son de CAD o calculadas.

![Conjunto visto desde atrás](img/conjunto_atras.png)

## Pantalla para la que está hecho

Newhaven Display **NHD-7.0-HDMI-HR-RSXP**: 7.0″, 1024 × 600, IPS, 1100 cd/m², entrada HDMI, sin touch. Datos de su hoja: alimentación de 5.0 a 7.0 V, 1.2 A típico y 1.5 A máximo a 5 V, operación de −20 a +70 °C.

- Precio leído en la página de Newhaven el 2026-12-17: $1,960.26 MXN, con la leyenda «Inc. Tax». No dice cuánto cuesta el envío a México ni si eso cubre la importación. **No apareció en Amazon México ni en MercadoLibre.** Ya está en la lista de materiales del repositorio.
- No trae touch. La aplicación no lo usa: se maneja con los botones del manubrio.
- El marco usa los cuatro barrenos de las orejas de esa pantalla (179.28 × 76.2 mm entre centros). Con otra pantalla solo cambia el marco (`marco()` en `geometria.py`); eslabón y abrazadera quedan igual.
- Las cotas de la pantalla salen del dibujo del fabricante. Tres las medí yo sobre el dibujo, con ±0.5 mm: la cara trasera de la tarjeta y la posición de los conectores HDMI y de corriente. El peso no está publicado: supuse 0.35 kg.

## Piezas

| Pieza | Archivo | Caja (mm) | Volumen macizo |
|---|---|---|---|
| Barra de prueba (primero) | `salida/stl/barra_prueba.stl` | 190.8 × 13.7 × 16.0 | 14.9 cm³ |
| Marco | `salida/stl/marco.stl` | 190.8 × 113.0 × 32.5 | 112.0 cm³ |
| Eslabón | `salida/stl/eslabon.stl` | 66.0 × 43.5 × 26.0 | 22.5 cm³ |
| Mordaza con oreja, tubo de 25.4 | `salida/stl/mordaza_25.4.stl` | 43.0 × 86.5 × 19.6 | 40.8 cm³ |
| Tapa, tubo de 25.4 | `salida/stl/tapa_25.4.stl` | 36.0 × 54.0 × 19.6 | 27.7 cm³ |
| Mordaza con oreja, tubo de 22.2 | `salida/stl/mordaza_22.2.stl` | 43.0 × 86.5 × 19.6 | 43.0 cm³ |
| Tapa, tubo de 22.2 | `salida/stl/tapa_22.2.stl` | 36.0 × 54.0 × 19.6 | 29.9 cm³ |

Se imprime un solo juego de mordaza y tapa, el del diámetro del tubo. El juego de 25.4 completo son 203 cm³ macizos (217 g en ASA, 258 g en PETG); con relleno pesa menos, y ese dato lo da el laminador.

`salida/placa_impresion.3mf` trae las seis piezas ya orientadas; hay que borrar el juego de abrazadera que no se use. La barra de prueba va aparte, en su STL. `salida/soporte_pantalla.step` es el conjunto armado con la pantalla, el tubo, las clavijas y los tornillos como cuerpos de referencia.

![Piezas orientadas para imprimir](img/placa_impresion.png)

## Ajustes

El tubo queda detrás de la pantalla, paralelo a su lado largo. Con el tubo horizontal:

1. **Abrazadera al tubo**, con una tira de hule de 1 mm. Antes de apretar gira sobre el tubo, y eso inclina la pantalla hacia arriba o hacia abajo. También se desliza a lo largo.
2. **Bisagra**, en pasos de 10°. Gira la pantalla hacia la izquierda o la derecha. Lleva un tornillo de pivote y uno de índice; los barrenos están en vernier y `revisar.py` imprime qué par coincide en cada paso.
3. **Nivel** (giro de la pantalla sobre su centro): continuo dentro de ±16° alrededor de horizontal y de vertical, sin quitar la pantalla. Para otros ángulos el marco tiene doce cajas, pero cambiar los espárragos de caja obliga a quitar la pantalla.

Con el tubo vertical (nivel a 90°) los dos primeros se intercambian: la abrazadera gira la pantalla a los lados y la bisagra la inclina.

Rango libre de la bisagra, calculado con un tubo de 260 mm de largo:

| Nivel de la pantalla | Con clavijas en ángulo | Con clavijas rectas |
|---|---|---|
| Horizontal | −40° a +40° | −30° a +40° |
| +16° | −20° a +40° | −20° a +40° |
| −16° | −20° a +20° | −10° a +20° |
| Vertical (+90°) | −40° a +60° | −40° a +60° |

Signos: en la bisagra, negativo es cuando el extremo del tubo del lado de los conectores (el izquierdo, visto desde atrás) se acerca a la pantalla. En el nivel, +16° es la pantalla girada 16° en sentido horario respecto del tubo, vista desde atrás. El nivel a −90° no se revisó.

## Cables

HDMI y corriente entran **por detrás** de la pantalla, perpendiculares a ella. Con clavijas rectas estorban al tubo, así que el soporte está pensado para:

- un **adaptador HDMI a 90°** que salga hacia la izquierda vista desde atrás, de 22 mm de ancho o menos y 20 mm de alto o menos. La boca del conector tiene un lado ancho y uno angosto, el de las esquinas recortadas. Según el plano, el angosto mira a la izquierda, y hacia él tiene que salir el adaptador. Los juegos de «90° y 270°» traen los dos sentidos;
- una **clavija de barril de 5.5 × 2.1 mm**, acodada, con el brazo hacia arriba y de 15 mm de alto o menos sobre el conector. El centro es positivo.

La pantalla pide 5.0 V o más en ese conector, medidos con la imagen encendida. El diagrama y las mediciones están en [`docs/cableado/3-pantalla.html`](../../docs/cableado/3-pantalla.html).

La viga de arriba del marco tiene dos muescas para amarrar cada cable con un cincho. Ni el HDMI ni el barril tienen seguro: sin el cincho, la vibración los saca. El cable plano de la pantalla queda detrás de un labio protector; no debe doblarse ni quedar tirante.

## Tornillería (toda M5, inoxidable A2)

| Cantidad | Pieza | Dónde |
|---|---|---|
| 6 | Tornillo Allen DIN 912 M5 × 35 | 4 en las orejas de la pantalla, 2 en la bisagra |
| 2 | Tornillo Allen DIN 912 M5 × 55 | Abrazadera |
| 4 | Tornillo de cabeza hexagonal DIN 933 M5 × 30 | Espárragos de la junta de nivel, pegados en su caja |
| 12 | Tuerca de seguridad DIN 985 M5 | Todas las uniones |
| 4 | Rondana plana DIN 125 M5 (10 mm) | Tuercas de las orejas |
| 12 | Rondana ancha DIN 9021 M5 (15 mm) | Abrazadera, bisagra y junta de nivel |
| 1 | Tira de hule de 1 mm, 36 × 76 mm (36 × 66 para tubo de 22.2) | Entre tubo y abrazadera, con la unión del lado de la ranura, sin encimar |
| 2 | Cincho de 4.8 mm | Cables |

Falta comprar además un cable de retención: el soporte no debe ser lo único que detenga la pantalla. Todo esto es un solo renglón en la lista de materiales, todavía sin precio.

## Impresión

Recomendación de la revisión; no se ha probado.

### Primero, la barra de prueba

![Barra de prueba](img/barra_prueba.png)

`salida/stl/barra_prueba.stl` es la viga de arriba del marco con sus dos postes: unos 19 g en PETG o 16 g en ASA. Se puede imprimir antes de que llegue la pantalla, y dice si el filamento encoge demasiado para que entren los cuatro tornillos.

1. Imprimirla con el mismo material, los mismos ajustes y la misma orientación que llevará el marco. Dejarla enfriar.
2. Medir las dos costillas con vernier: 140.00 mm entre las caras de afuera y 134.00 entre las de adentro. El promedio debe dar 137.00. Promediar quita el error del grosor de la pared.
3. **Si el promedio sale de 136.42 o más, el marco queda sin corregir nada.** Si sale menos, escalar todas las piezas en X y Y por 137.00 ÷ promedio.
4. Probar en la caja del centro un tornillo de cabeza hexagonal M5: entra a mano y no gira. Es la misma caja de los espárragos.
5. Cuando llegue la pantalla, presentar la barra en las orejas.

El límite es calculado: los tornillos M5 admiten 0.76 mm de error entre barrenos, 0.42 % de contracción. El ASA suele encoger más que eso y el PETG menos.

### Todas las piezas

- Material: ASA. El PETG sirve, pero cede más bajo las rondanas con el calor.
- Las piezas ya vienen orientadas y **ninguna necesita soportes**: el marco con la cara trasera en la cama, el eslabón con el eje de la bisagra vertical, la mordaza con la cara de la oreja abajo y la tapa con la cara exterior abajo.
- El marco mide 190.8 × 113 mm: cabe en una cama de 256 mm, no en una de 180.
- Cuatro perímetros y relleno de 40 % o más. En ASA, el marco con cámara cerrada y brim de 5 a 8 mm.
- Compensación de pata de elefante de 0.15 mm en el marco, para que el cono de centrado asiente.
- Los barrenos de las orejas van a 6.0 mm para dar margen.
- Los barrenos del pivote y del índice van a 5.2 mm. Si el tornillo no entra, repasar con broca de 5.

## Armado

1. Pegar los cuatro tornillos de cabeza hexagonal en las cajas de 0°, 90°, 180° y 270° del frente del cubo del marco. Con la pantalla puesta ya no entran.
2. Atornillar el marco a las orejas de la pantalla: M5 × 35 desde el frente, rondana plana y tuerca atrás.
3. Asentar el eslabón sobre el cono y los espárragos. Rondana ancha y tuerca en los cuatro: dos aprietan el eslabón y dos quedan contra el marco.
4. Unir la mordaza al eslabón con el pivote y el índice, rondana ancha en los dos lados.
5. Poner la tira de hule en el tubo, cerrar mordaza y tapa con los M5 × 55 y rondanas anchas.
6. Conectar los cables, amarrarlos a la viga y poner el cable de retención.

Aprietes, medidos por encima del arrastre de la tuerca de seguridad: 1.0 N·m en la abrazadera y en los espárragos, 1.5 N·m en la bisagra. Reapretar a las 24 horas y después de la primera vez que se caliente. Son valores calculados para no aplastar el plástico; falta comprobar que la abrazadera no gire con ese apriete.

## Lo que hay que saber antes de usarlo

- **Vibración.** La primera frecuencia propia calculada del conjunto cae entre 35 y 115 Hz según el método (±30 %). La ZX-6R es de cuatro cilindros y pasa por esa banda cada vez que sube de vueltas: de 1,050 a 3,450 rpm con su vibración de segundo orden y de 2,100 a 6,900 con la de primero. No se resuelve cambiando una cota. Antes de rodar hay que hacer una prueba de golpe con acelerómetro en la pieza impresa. Lo indicado en esta moto es un segundo punto de apoyo o montarlo en una parte aislada.
- **Agua.** El marco es abierto: no protege la tarjeta de la pantalla de la lluvia ni del lavado, y la hoja de la pantalla no declara ningún grado IP.
- Las rondanas anchas no son opcionales: con rondana de 10 mm el plástico cede bajo el apriete.
- El diámetro del tubo no está confirmado. Para otro diámetro se cambia `TUBO` en `geometria.py`.

## Cómo se revisó

- `revisar.py`: 138 revisiones sobre la geometría (holguras con la pantalla, pasos de la bisagra, choques en las poses, largos de tornillo, paredes mínimas, barra de prueba), 0 fallas.
- Revisión independiente desde cuatro ángulos (impresión, resistencia, armado, pantalla y cables), con un verificador por ángulo. Sus cambios ya están aplicados: rondanas anchas, espárragos fijos, barrenos de oreja más holgados, labio del flex más grueso, muescas de cincho, tornillos de la abrazadera más largos.
- En Fusion: cada pieza es un solo sólido, su volumen y su caja coinciden con lo calculado, y no hay choques entre piezas ni contra las referencias, tampoco con el nivel en −16°, +16° y 90° ni con la bisagra de −60° a +60°. Un control con el eslabón metido 5 mm en el marco sí marca choque (6,355 mm³).
- Barra de prueba: sus postes y barrenos coinciden punto por punto con los del marco. Corrida 0.3 mm, la comparación sí falla; metida 5 mm en las orejas, sí marca choque.
- Los STL se leyeron fuera de Fusion: están en milímetros, cerrados, apoyados en Z 0 y con el mismo volumen.

## Archivos

| Archivo | Qué es |
|---|---|
| `geometria.py` | Cotas y sólidos. Es la fuente de verdad. |
| `revisar.py` | Revisiones sin CAD. `python3 revisar.py` |
| `construir.py` | Construye, verifica y exporta en Fusion, un paso por llamada. |
| `capturar.py` | Capturas desde Fusion. |
| `salida/` | STL, STEP y 3MF exportados de Fusion. |
| `img/` | Capturas. |

Documento de Fusion: **Soporte pantalla telemetría**, en Default Project. La barra es el componente «Barra de prueba (imprimir primero)».
