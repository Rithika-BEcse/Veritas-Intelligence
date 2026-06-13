# 🚀 Veritas Intelligence

> Enterprise AI-powered Document Intelligence Platform for Semantic Search, Knowledge Graphs, and Retrieval-Augmented Generation (RAG).

<img width="1324" height="1024" alt="insights png" src="https://github.com/user-attachments/assets/716cb08e-afb3-40e1-a5ab-319f7b8bb837" />

---

## 📖 Overview

Veritas Intelligence is a production-grade enterprise SaaS platform designed to transform unstructured documents into searchable, intelligent knowledge.

The platform combines modern AI pipelines, vector search, knowledge graph extraction, semantic retrieval, and cloud-native deployment to enable organizations to discover insights hidden inside large document repositories.

---

## ✨ Features

### 📂 Document Management

* Multi-tenant document storage
* Secure file ingestion
* Metadata extraction
* Version tracking

### 🤖 AI Intelligence

* Semantic document search
* Vector embedding retrieval
* Knowledge graph generation
* Entity & relationship extraction
* AI-powered question answering
* Retrieval-Augmented Generation (RAG)

### ⚡ Enterprise Infrastructure

* JWT Authentication
* API Gateway Architecture
* Redis Semantic Cache
* PostgreSQL + pgvector
* Dockerized Services
* Kubernetes Deployment
* GitHub Actions CI/CD

### 📊 Analytics & Monitoring

* Document ingestion analytics
* Query performance tracking
* Usage monitoring
* System health dashboards

---

## 🏗️ System Architecture

<img width="1536" height="1024" alt="architecture png" src="https://github.com/user-attachments/assets/6c6f456d-a8f8-41d9-acee-ce1d2f252219" />


```text
Frontend (React + TypeScript)
            │
            ▼
    Go API Gateway
 JWT • SSE • Routing
            │
            ▼
     FastAPI Backend
            │
 ┌──────────┼──────────┐
 ▼          ▼          ▼
Redis   PostgreSQL   AI Engine
Cache    pgvector    Inference
```

---

## 🖥️ Technology Stack

| Layer    | Technologies             |
| -------- | ------------------------ |
| Frontend | React, TypeScript, Vite  |
| Backend  | FastAPI, Python          |
| Gateway  | Go                       |
| Database | PostgreSQL, pgvector     |
| Cache    | Redis                    |
| AI Layer | LangGraph, RAG Pipelines |
| DevOps   | Docker, Kubernetes       |
| CI/CD    | GitHub Actions           |

---

## 📸 Project Screenshots

### Frontend Workspace

<img width="1283" height="1024" alt="dashboard png" src="https://github.com/user-attachments/assets/c7cb0af0-cb7d-4bf6-afaf-72685d8e21ab" />


### Backend API

<img width="1242" height="930" alt="overview png" src="https://github.com/user-attachments/assets/cb2562f0-9ba3-4a0f-b9c0-c96d0ef2fea8" />


### Edge Gateway

<img width="1280" height="1024" alt="gateway png" src="https://github.com/user-attachments/assets/fa35a983-de9e-41a0-98f2-127b297e978c" />


---

## 🚀 Local Development

### Clone Repository

```bash
git clone https://github.com/yourusername/veritas-intelligence.git
cd veritas-intelligence
```

### Configure Environment

```bash
cp .env.example .env
```

### Start Services

```bash
docker compose up --build
```

### Service

| Service     |                       |
| ----------- | 
| Frontend    | 
| Gateway     | 
| Backend API | 
| Mock vLLM   | 

---

## 🗄️ Database Migration

```bash
docker compose exec backend alembic upgrade head
```

or

```bash
make migrate
```

---

## ☸️ Kubernetes Deployment

Build production images:

```bash
make docker-build
```

Publish images:

```bash
make docker-publish
```

Deploy:

```bash
kubectl apply -f k8s/production-deployment.yaml
```

---

## 📁 Project Structure

```text
veritas-intelligence/

├── backend/
├── frontend/
├── gateway/
├── k8s/
├── migrations/
├── .github/
│   └── workflows/
│
├── database.sql
├── docker-compose.yml
├── Makefile
├── README.md
├── LICENSE
└── .env.example
```

---

## 🔐 Security

* JWT Authentication
* Multi-Tenant Isolation
* Role-Based Access Control
* API Gateway Validation
* Rate Limiting
* Secure Container Deployment

---

## 🔮 Future Roadmap

* Real vLLM Integration
* Hybrid Search Retrieval
* Enterprise SSO
* Observability Dashboard
* Distributed Vector Database
* Agentic AI Workflows

---

## 👨‍💻 Author

**Rithika L**

BE - Computer Science & Engineering

Passionate about:

* Artificial Intelligence
* Data Analytics
* Machine Learning
* Cloud Computing
* Enterprise Software Engineering

---

## 📜 License

Released under the MIT License.
