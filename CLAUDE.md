# ForeignEye Project Guide

## 1. Project Purpose
AI 기반 기술 뉴스 지식 그래프 시각화 및 인사이트 플랫폼.
(Information -> Knowledge Graph -> Insight)

## 2. Architecture Strategy
* **Polyglot Persistence:** MySQL (정형) + Neo4j (그래프)
* **Backend:** Flask (Python 3.11) + Celery/Redis (Async ETL)
* **Frontend:** React (Vite) + React Flow + Chakra UI
* **Deployment:** Docker Compose All-in-One

## 3. Core Workflows
* **Data Ingestion:** `etl.run` (GNews -> LLM -> DB)
* **Live ETL:** `POST /api/v1/admin/collect` -> `celery_tasks.py`
* **Visualization:** Neo4j Query -> `getLayoutedElements` (Dagre) -> React Flow

> ℹ️ 상세 문서는 `agent_docs/` 폴더를 참조하세요.