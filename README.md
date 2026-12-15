# 📈 Financial Data Platform

## 📌 Project Overview

**Financial Data Platform** is an end-to-end Data Engineering and AI portfolio project designed to build a modern platform for collecting, processing, storing, and analyzing real-time financial market data.

The project follows an incremental development approach inspired by real-world data engineering practices. Each sprint delivers a functional milestone, starting from a simple Proof of Concept (POC) and progressively evolving into a complete production-ready data platform.

Current milestone (**Sprint 1**) implements a complete real-time ingestion pipeline:

**Finnhub API → Kafka → PostgreSQL**

---

# 🎯 Objectives

* Build a real-time financial data ingestion pipeline.
* Store streaming market data in PostgreSQL.
* Process data using modern Data Engineering tools.
* Develop forecasting and anomaly detection models.
* Expose predictions through REST APIs.
* Build interactive dashboards.
* Follow Docker, Git, CI/CD and MLOps best practices.

---

# 🛠️ Tech Stack

| Category            | Technologies                                   |
| ------------------- | ---------------------------------------------- |
| Programming         | Python                                         |
| Streaming           | Apache Kafka                                   |
| Database            | PostgreSQL                                     |
| Orchestration       | Apache Airflow *(planned)*                     |
| Data Transformation | dbt *(planned)*                                |
| Big Data            | Apache Spark *(planned)*                       |
| Machine Learning    | Prophet, Isolation Forest, FinBERT *(planned)* |
| API                 | FastAPI *(planned)*                            |
| Dashboard           | Power BI *(planned)*                           |
| Containerization    | Docker & Docker Compose                        |
| Version Control     | Git & GitHub                                   |

---

# ✅ Sprint 1 — Proof of Concept

The first sprint focuses on building a minimal but fully functional streaming pipeline.

### Implemented features

* Docker environment
* PostgreSQL container
* Apache Kafka (KRaft mode)
* Python Producer
* Finnhub API integration
* Real-time Kafka Producer
* Python Consumer
* PostgreSQL persistence
* SQL schema initialization
* Continuous streaming every 5 seconds
* GitHub repository initialization

Current architecture:

```text
Finnhub API
      │
      ▼
Python Producer
      │
      ▼
Apache Kafka
      │
      ▼
Python Consumer
      │
      ▼
PostgreSQL
```

---

# 📂 Project Structure

```text
financial-data-platform/
│
├── src/
│   ├── config.py
│   │
│   └── ingestion/
│       ├── producer/
│       │   ├── api_client.py
│       │   ├── producer.py
│       │   └── __init__.py
│       │
│       └── consumer/
│           ├── consumer.py
│           ├── database.py
│           ├── models.py
│           └── __init__.py
│
├── database/
│   └── init.sql
│
├── docker/
│
├── data/
│
├── docs/
│
├── notebooks/
│
├── tests/
│
├── requirements.txt
├── docker-compose.yml
├── .env
├── .gitignore
└── README.md
```

---

# 🚀 Current Status

✅ Sprint 1 completed

The platform is able to:

* Retrieve real-time stock prices from the Finnhub API.
* Publish market data to Apache Kafka.
* Consume Kafka messages continuously.
* Store normalized financial data into PostgreSQL.
* Run continuously as a streaming pipeline.

---

# 📅 Roadmap

* ✅ Sprint 1 — Real-time ingestion (Kafka + PostgreSQL)
* 🔜 Sprint 2 — Data lake & Spark processing
* 🔜 Sprint 3 — Data Warehouse with dbt
* 🔜 Sprint 4 — Machine Learning pipeline
* 🔜 Sprint 5 — FastAPI
* 🔜 Sprint 6 — Dashboard & Monitoring
* 🔜 Sprint 7 — CI/CD & Deployment

```
```
Data provided by CoinGecko