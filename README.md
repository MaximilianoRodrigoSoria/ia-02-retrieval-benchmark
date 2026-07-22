<p align="center">
<a href="https://www.linkedin.com/in/soriamaximilianorodrigo/" target="_blank" rel="noopener noreferrer">
<img width="100%" height="100%" src="docs/img/banner.gif" alt="ia-02-retrieval-benchmark"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square" alt="Python-3.11+">
  <img src="https://img.shields.io/badge/benchmark-retrieval-14B8A6?style=flat-square" alt="benchmark-retrieval">
  <img src="https://img.shields.io/badge/metrics-recall%2FMRR%2FnDCG-22D3EE?style=flat-square" alt="metrics-recall%2FMRR%2FnDCG">
  <img src="https://img.shields.io/badge/tests-pytest-1DE9B6?style=flat-square" alt="tests-pytest">
</p>

<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=22&pause=1000&color=1DE9B6&center=true&vCenter=true&width=820&lines=misma+pregunta%2C+varias+estrategias;recall%40k+%C2%B7+MRR+%C2%B7+nDCG+%C2%B7+p50%2Fp95;calidad+vs+latencia+vs+costo" alt="typing SVG">
</p>

<hr/>

<h1 align="center">ia-02-retrieval-benchmark</h1>

<p align="center">
<b>Harness de benchmark</b> que corre la misma pregunta por varias estrategias de retrieval y las compara por calidad, latencia y costo.
</p>

## ¿Qué resuelve este proyecto?

Cada técnica de retrieval mejora en un eje y empeora en otro; sin un banco de pruebas, elegir es anecdótico. Este harness ejecuta todas las estrategias registradas sobre un dataset con *ground truth* y produce un cuadro comparable con **calidad** (recall@k, MRR, nDCG), **latencia** (p50/p95) y un proxy de **costo**. Es la infraestructura de evaluación que consumen los demás proyectos de retrieval.

## ¿Qué pasos sigue?

Cada estrategia es un `callable (query, k) -> ids`; el runner mide calidad y tiempos por caso y agrega por estrategia, ordenando por nDCG.

```mermaid
flowchart TB
    DS[(Dataset + ground truth)] --> RUN[Runner]
    RUN --> S1[estrategia A]
    RUN --> S2[estrategia B]
    S1 & S2 --> SC[Scorer: recall/MRR/nDCG/latencia]
    SC --> REP[Tabla comparativa]
```

## Componentes principales

- **`BenchmarkHarness`** — registra estrategias y corre el dataset.
- **`EvalCase`** — consulta + ids relevantes (ground truth).
- **`ia_core.metrics`** — `recall_at_k`, `mrr`, `ndcg_at_k` puras y testeadas.
- **`format_table`** — reporte legible por estrategia.

## ¿Por qué así?

Las estrategias se enchufan por un contrato mínimo, así que agregar una técnica no toca el runner. Reportar **siempre las tres dimensiones** (calidad, latencia, costo) evita optimizar una métrica única y engañosa.

## Uso

```bash
pip install -e ".[dev]"
pytest -q
```

> Parte del portafolio de **Maximiliano Rodrigo Soria** — capa de IA sobre el ecosistema
> de 9 backends. Corre **offline** (embedder por hashing + LLM stub deterministas);
> en producción se cambian los adaptadores por los reales (IA-07 local / API OpenAI-compatible)
> por los mismos puertos. Diseño y contrato completos en [`TASK.md`](./TASK.md).
