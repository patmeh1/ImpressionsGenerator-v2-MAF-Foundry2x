# Impressions Generator v2 — MAF + Azure AI Foundry SDK 2.x

A healthcare radiology/oncology AI application that generates clinical report
sections (findings, impressions, recommendations) in each doctor's unique
writing style, powered by a **multi-agent pipeline** built on
**Microsoft Agent Framework (MAF)** with **Azure AI Foundry SDK 2.x**
(`azure-ai-projects`) for unified model and project management.

## Architecture

```
User → FastAPI → MAF Supervisor Agent  (Foundry SDK 2.x AIProjectClient)
                    ├── Style Analyst Agent  ──► Cosmos DB
                    ├── Clinical RAG Agent   ──► Azure AI Search
                    ├── Report Writer Agent  ──► Azure OpenAI (GPT-5.2) via Foundry
                    ├── Grounding Agent      ──► Azure OpenAI (validation) via Foundry
                    └── Clinical Reviewer    ──► Azure OpenAI (peer review) via Foundry
                    
                    ──► OpenTelemetry (audit, monitoring)
```

### Agents

| Agent | Role | Pattern |
|---|---|---|
| Style Analyst | Extracts & maintains doctor writing style profiles | Tool Agent |
| Clinical RAG | Searches Azure AI Search for relevant historical notes | Tool Agent |
| Report Writer | Generates findings/impressions/recommendations | Core LLM Agent |
| Grounding Validator | AI-powered grounding check with confidence scores | Peer Review |
| Clinical Reviewer | Reviews for medical accuracy & style adherence | Peer Review |
| Supervisor | Orchestrates pipeline, decides accept/revise | MAF Supervisor |

## What's Different in This Variant

This variant layers **two frameworks** together:

| Component | Description |
|---|---|
| **Microsoft Agent Framework (MAF)** | `agent-framework-core` — provides `BaseAgent` lifecycle hooks, orchestration patterns, and agent composition |
| **Azure AI Foundry SDK 2.x** | `azure-ai-projects>=1.0.0b9` — provides `AIProjectClient` for unified credential management, model inference, and project-level tooling |

The base v2 project uses the `openai` SDK directly. This variant routes all
model calls through the Foundry `AIProjectClient`, which supplies the
`AzureOpenAI` chat client under the hood.

## Tech Stack

- **Backend:** Python 3.11, FastAPI, Microsoft Agent Framework, Azure AI Foundry SDK 2.x
- **Frontend:** Next.js 14, React 18, TailwindCSS
- **AI:** Azure OpenAI GPT-5.2 (swedencentral) via Foundry AIProjectClient
- **Data:** Azure Cosmos DB, Azure AI Search, Azure Blob Storage
- **Infra:** Bicep IaC, Azure Container Apps, Azure Static Web Apps
- **Observability:** OpenTelemetry, Azure Monitor, Application Insights
- **Auth:** Microsoft Entra ID (Azure AD)
- **CI/CD:** GitHub Actions

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 20+
- Azure CLI
- Azure subscription with OpenAI access

### Backend
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env  # Configure Azure credentials
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Deploy
```bash
# Step-by-step deployment with progress checks
./infrastructure/scripts/deploy.ps1 -Environment dev
```

## Deployment Guide

See [DEPLOYMENT.md](DEPLOYMENT.md) for the complete step-by-step deployment
guide with progress checks for each component, roles & permissions setup,
and troubleshooting.

## Testing

```bash
# Backend tests
cd backend && pytest tests/ --cov=app

# Frontend tests
cd frontend && npm test

# E2E tests
cd tests && npx playwright test

# Integration tests
cd tests/integration && pytest
```

## License

MIT
