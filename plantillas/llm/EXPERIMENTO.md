# Experimento: <nombre corto>

> Se completa y se revisa **antes** de gastar. Principios L2–L7.

## Pregunta y decisión
- Pregunta: <qué queremos saber>
- Decisión que habilita: <qué se adopta o descarta según el resultado>

## Brazos
| Brazo | Prompt (versión) | Modelo | Parámetros | Contexto inyectado |
|---|---|---|---|---|
| base | prompts/<etapa>/vN.md | | | |
| candidato | prompts/<etapa>/vN+1.md | | | |

## Conjunto de referencia (golden)
- Ubicación en git: <ruta>
- Tamaño y composición: <n casos; cómo se eligieron>
- Excluye salidas generadas por este mismo laboratorio (evita autoconfirmación).

## Medición
- Métrica principal y cómo se calcula: <…>
- Juez: determinista | LLM ciego al brazo (prompt del juez versionado en <ruta>)
- N por caso: <≥3>
- Umbral de adopción: <ej. +5 pp sin empeorar más de 1 caso>
- Métricas secundarias: costo por caso, latencia p50/p95, tasa de lectura de caché

## Presupuesto
- Tokens estimados: <…> · Costo estimado: <…> · Autorizado por: <rol> · Fecha: <…>

## Resultado
- Veredicto: ADOPTAR | NO ADOPTAR | NO CONCLUYENTE
- Base: <media ± σ> → Candidato: <media ± σ>
- Casos que empeoran: <ids>
- Costo y latencia: <…>
- Commit de adopción (si aplica), incluyendo la actualización del golden: <…>
