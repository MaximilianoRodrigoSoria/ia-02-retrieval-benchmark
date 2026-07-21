# IA-02 · Retrieval Benchmark Harness

> Propuesta técnica independiente. Un servicio que corre la **misma pregunta** por
> varias estrategias de retrieval y grafica **precisión / latencia / costo de tokens**.
> Encaja con tu skill `metricas`. Estándar `base-api` (Java 21 + Spring Boot 4, hexagonal).

---

## 1. Contexto y objetivo

Cada técnica de retrieval (naive, HyDE, query expansion, hybrid, reranking) mejora
en un eje y empeora en otro. Sin un banco de pruebas, la elección es anecdótica.

**Objetivo:** construir un *harness* reproducible que, dado un dataset de preguntas
con *ground truth*, ejecute todas las estrategias registradas y produzca un cuadro
comparativo con **calidad** (recall@k, MRR, nDCG), **latencia** (p50/p95) y **costo**
(tokens de entrada/salida, llamadas al LLM). Es la infraestructura de evaluación que
consumen IA-01, IA-03 y IA-08.

## 2. Alcance

**In:** registro de estrategias vía puerto común, runner por dataset, cálculo de
métricas, persistencia de corridas, dashboard/reporte, comparación entre corridas.

**Out:** implementación interna de cada estrategia (viven en sus proyectos); labeling
del ground truth (se reusa el de IA-01).

## 3. Decisiones arquitectónicas (trade-offs)

| Decisión | Elección | Trade-off |
|----------|----------|-----------|
| Extensibilidad | Cada estrategia implementa `RetrievalStrategyPort` | Agregar una técnica = un adaptador, sin tocar el runner |
| Ejecución | Paralela por estrategia con Virtual Threads (Java 21) | Aprovecha I/O-bound; corridas rápidas |
| Reproducibilidad | Semilla fija + versión de modelo/estrategia registradas | Comparaciones justas entre corridas |
| Persistencia | Corridas en PostgreSQL (schema propio) | Historial y regresión temporal |
| Costo | Contador de tokens por estrategia | Hace visible el trade-off calidad/costo |

## 4. Arquitectura

```mermaid
flowchart TB
    DS[(Dataset Q + ground truth)] --> RUN[Benchmark Runner]
    subgraph Estrategias
      S1[naive]:::s
      S2[HyDE · IA-01]:::s
      S3[query expansion]:::s
      S4[hybrid · IA-03]:::s
      S5[+ reranking cross-encoder]:::s
    end
    RUN --> S1 & S2 & S3 & S4 & S5
    S1 & S2 & S3 & S4 & S5 --> SCORE["Scorer<br/>recall@k · MRR · nDCG · latencia · tokens"]
    SCORE --> DB[(PostgreSQL<br/>corridas)]
    DB --> REP[Reporte / Dashboard<br/>Grafana · HTML]
    classDef s fill:#0b3,stroke:#0f6,color:#fff
```

## 5. Stack por capa

- **Backend (JVM):** `retrieval-benchmark-service`, Java 21 + Spring Boot 4 hexagonal.
  `domain` (métricas, corrida), `application` (`RunBenchmarkUseCase`), `infrastructure`
  (adaptadores por estrategia, JPA/PostgreSQL, Flyway). Virtual Threads para fan-out.
- **Estrategias:** adaptadores que llaman al pipeline Python de `mk5-toolkit` o a los
  servicios IA-01/IA-03 vía REST; reranking con cross-encoder (bge-reranker) por puerto.
- **Métricas y costo:** Micrometer + Prometheus; contador de tokens propio.
- **Reporte:** panel Grafana + export HTML estático (reusa estilo de tus infografías).

## 6. Contrato

```
POST /v1/benchmarks/run
{ "datasetId":"ecosistema-v1", "strategies":["naive","hyde","hybrid"], "k":8 }
→ 202 { "runId":"..." }

GET /v1/benchmarks/{runId}
→ 200 { "results":[ { "strategy","recallAtK","mrr","ndcg","p95Ms","tokensIn","tokensOut" } ] }

GET /v1/benchmarks/compare?runA=..&runB=..   # regresión entre corridas
```

## 7. Roadmap por fases

1. **F1 — Núcleo:** puerto de estrategia, runner secuencial, scorer, persistencia.
2. **F2 — Paralelo + costo:** Virtual Threads, contador de tokens, latencia p50/p95.
3. **F3 — Estrategias reales:** adaptadores naive/HyDE/hybrid/reranking.
4. **F4 — Dashboard + regresión:** Grafana, export HTML, endpoint `compare`.

## 8. Observabilidad, seguridad y testing

- **Observabilidad:** cada corrida emite spans y métricas; el propio harness es un
  caso de uso instrumentado con tu `UseCaseMetricsAspect`.
- **Seguridad:** datasets y ground truth sin PII; si el corpus es sensible, backend
  local (IA-07).
- **Testing:** Testcontainers (PostgreSQL), estrategias mockeadas para el runner,
  test que verifica determinismo con semilla fija, ArchUnit para la regla hexagonal.

## 9. Riesgos y mitigaciones

| Riesgo | Mitigación |
|--------|-----------|
| Ground truth sesgado | Documentar cómo se etiquetó; revisión cruzada |
| Comparaciones injustas (versiones distintas) | Registrar versión de modelo/estrategia en cada corrida |
| Métrica única engañosa | Reportar siempre las tres dimensiones (calidad, latencia, costo) |

## 10. Definition of Done

- [ ] Estrategias enchufables por puerto; agregar una no toca el runner.
- [ ] Corridas persistidas y comparables en el tiempo.
- [ ] Reporte con calidad + latencia + costo por estrategia.
- [ ] Ejecución paralela con Virtual Threads; determinismo con semilla.
- [ ] Testcontainers + ArchUnit verdes; CI en verde.
