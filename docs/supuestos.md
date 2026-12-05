# Supuestos de negocio (T4) · datos 100 % SINTÉTICOS

Todo lo de esta tabla es **estimación del equipo**, salvo lo marcado con (E) que viene de las entrevistas (`entrevistas.md`).

## Negocio modelado
Panadería de barrio en Santiago. Producción diaria, sin posibilidad de reponer durante el día (E3).

| Producto | Demanda base (u/día) | Efecto finde | Efecto lluvia | Precio CLP | Costo CLP |
|---|---|---|---|---|---|
| Marraqueta | 210 | ×1,30 | ×0,92 | 250 | 120 |
| Hallulla | 140 | ×1,20 | ×0,93 | 250 | 115 |
| Pan de molde | 45 | ×1,10 | ×1,00 | 2.200 | 1.300 |
| Empanada (24 por bandeja, E1) | 170 | ×1,45 | ×1,15 | 1.800 | 900 |
| Torta | 8 | ×1,80 | ×1,00 | 14.000 | 7.000 |

## Otros efectos
- Quincena / fin de mes (días 1-2, 15-16, 30-31): ×1,08.
- Feriados de Chile (librería `holidays`): ×1,05 a ×1,50 según producto.
- Fiestas Patrias (empanada ×2,2) y Navidad/Año Nuevo (torta ×2,5).
- Eventos puntuales (~2 % de los días, encargos grandes): ×1,3 a ×1,8 (E2).
- Tendencia: +5 % en el período. Clima simulado con estacionalidad de Santiago.

## Cómo se simula el "a ojo"
Producción = promedio del mismo día de las últimas 4 semanas × ~1,06 (colchón informal, E2). Las ventas se recortan cuando se agota (venta perdida, E3).

## Resultado de línea base (historia 1-jun-2025 a 4-dic-2026, 552 días)
| Indicador | Valor |
|---|---|
| Merma | ~6 % de lo producido |
| Venta perdida | 6 a 11 % (torta ~31 %) |
| Días con algún quiebre | ~50 % |

Cifra a mejorar con el modelo: **ventas perdidas y merma vs. producir "a ojo"**.

## Límites honestos
- Son datos inventados: sirven para demostrar el método, no para afirmar resultados reales. Se dice así en la ficha.
- Piloto real: pasar a 1 local con su historial anonimizado.
