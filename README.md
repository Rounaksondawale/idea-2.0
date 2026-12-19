<div align="center">
  <img src="./assets/banner.svg" alt="FlowNet: AI fund tracking and fraud detection" width="100%">

  **iDEA 2.0 Hackathon · Union Bank of India problem statement · Team Eye_On_You**

  BiLSTM (93% accuracy) · Temporal Graph Network (95% accuracy, 100% recall, 0.98 AUC-ROC) · cycle detection on a live Neo4j graph
</div>

---

# 🔍 FlowNet — AI-Powered Fund Tracking & Fraud Detection

> **iDEA 2.0 Hackathon · PS3 · Team Eye_On_You**

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-teal?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![Neo4j](https://img.shields.io/badge/Neo4j-5.24-green?logo=neo4j&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.19-orange?logo=tensorflow&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-TGN-red?logo=pytorch&logoColor=white)

---

## 🚨 Problem Statement

Financial institutions process millions of transactions daily, making it difficult to detect sophisticated money laundering patterns such as:

- Structuring (Smurfing)
- Layering
- Circular Money Flows
- Dormant Account Abuse
- Sleeping Beauty Accounts
- Rapid Fund Movement Networks

Traditional rule-based systems often fail to identify these evolving patterns in real time.

---

## 💡 Solution

FlowNet is an AI-powered Financial Intelligence Platform that converts banking transactions into a live Neo4j Financial Intelligence Graph and analyzes them using three independent fraud detection engines running simultaneously.

### AI Engines

🧠 **BiLSTM Fraud Classifier**
- Detects suspicious account behavior
- Classifies fraud patterns
- Uses sequential transaction history

⚡ **Temporal Graph Network (TGN)**
- Detects layering and hidden transaction chains
- Learns temporal transaction relationships
- Captures evolving fraud behavior

🔄 **Cycle Detection Engine**
- Identifies circular money movement
- Detects A → B → C → A fund loops
- Flags potential laundering cycles

Investigators receive:

- Real-time alerts
- Interactive graph visualization
- Risk scoring
- One-click FIU-IND-ready forensic reports

---

## 🏗️ System Architecture

```text
                  ┌─────────────────────┐
                  │  Banking Data       │
                  │  Transactions       │
                  └──────────┬──────────┘
                             │
                             ▼
                  ┌─────────────────────┐
                  │     Supabase        │
                  │ Transaction Storage │
                  └──────────┬──────────┘
                             │
                             ▼
                  ┌─────────────────────┐
                  │       Neo4j         │
                  │ Financial Graph DB  │
                  └──────────┬──────────┘
                             │
        ┌────────────────────┼────────────────────┐
        ▼                    ▼                    ▼

 ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
 │   BiLSTM    │    │     TGN     │    │ Cycle Engine│
 │ Fraud Model │    │ Layering ML │    │ Graph AML   │
 └──────┬──────┘    └──────┬──────┘    └──────┬──────┘
        │                  │                  │
        └──────────────────┼──────────────────┘
                           ▼
                 ┌──────────────────┐
                 │ FastAPI Backend  │
                 └────────┬─────────┘
                          ▼
                 ┌──────────────────┐
                 │ React Dashboard  │
                 └──────────────────┘
```

---

## ✨ Key Features

### 🔍 Real-Time Fraud Detection

- Account-level risk analysis
- Transaction-level anomaly detection
- Layering identification
- Circular transaction detection

### 🌐 Financial Intelligence Graph

- Live Neo4j visualization
- Relationship exploration
- Transaction path analysis
- Multi-hop fund tracing

### 📊 Risk Analytics

- Risk scores
- Fraud confidence scores
- Account behavior analytics
- Fund flow monitoring

### 📄 Automated Investigation Reports

- One-click PDF generation
- Investigator summaries
- Transaction evidence
- FIU-ready format

### 🔐 Secure Authentication

- Clerk authentication
- JWT verification
- Protected routes

---

## 📁 Repository Structure

```text
idea-2.0/
│
├── backend/
│   ├── app/
│   │   ├── aml/
│   │   │   └── cycle_engine.py
│   │   │
│   │   ├── ml/
│   │   │   ├── model_runner.py
│   │   │   ├── tgn_runner.py
│   │   │   ├── advanced_fraud_bilstm.h5
│   │   │   ├── fraud_scaler.pkl
│   │   │   └── tgn_layering.pt
│   │   │
│   │   ├── reports/
│   │   │   └── fiu_report.py
│   │   │
│   │   ├── routers/
│   │   ├── db/
│   │   ├── auth.py
│   │   ├── config.py
│   │   └── main.py
│   │
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── screens/
│   │   ├── components/
│   │   ├── hooks/
│   │   └── lib/
│   │
│   └── package.json
│
└── README.md
```

---

# 🛠️ Tech Stack

| Category | Technology |
|-----------|-----------|
| Frontend | React + TypeScript + Vite |
| Styling | Tailwind CSS |
| Backend | FastAPI |
| Graph Database | Neo4j |
| Relational Storage | Supabase |
| Authentication | Clerk |
| AI Model | BiLSTM |
| Graph AI | Temporal Graph Network |
| Reporting | ReportLab |
| Deployment | Docker / Cloud Ready |

---

# 🚀 Installation Guide

## 1. Clone Repository

```bash
git clone https://github.com/Rounaksondawale/idea-2.0.git

cd idea-2.0
```

---

## 2. Backend Setup

```bash
cd backend

python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt

pip install torch reportlab openai
```

---

## 3. Configure Backend Environment

Create:

```text
backend/.env
```

```env
SUPABASE_URL=
SUPABASE_KEY=

NEO4J_URI=
NEO4J_USERNAME=
NEO4J_PASSWORD=
NEO4J_DATABASE=

CLERK_SECRET_KEY=
CLERK_JWKS_URL=

OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini

FRONTEND_ORIGIN=http://localhost:5173
```

---

## 4. Start Backend

```bash
uvicorn app.main:app --reload --port 8000
```

Backend:

```text
http://localhost:8000
```

Swagger Docs:

```text
http://localhost:8000/docs
```

---

## 5. Frontend Setup

```bash
cd frontend

npm install
```

Create:

```text
frontend/.env
```

```env
VITE_API_BASE=http://localhost:8000

VITE_CLERK_PUBLISHABLE_KEY=
```

---

## 6. Run Frontend

```bash
npm run dev
```

Frontend:

```text
http://localhost:5173
```

---

# 📈 Detection Pipeline

### Account Classification

```text
Last 30 Transactions
        │
        ▼
Feature Extraction
        │
        ▼
BiLSTM Model
        │
        ▼
Fraud Category + Confidence
```

### Layering Detection

```text
Transaction Stream
        │
        ▼
Neo4j Graph
        │
        ▼
Temporal Graph Network
        │
        ▼
Layering Probability
```

### Circular Flow Detection

```text
Account Graph
        │
        ▼
Cycle Search Engine
        │
        ▼
A → B → C → A Detection
```

---

# 🖥️ Dashboard Modules

| Module | Purpose |
|----------|----------|
| Alerts | Fraud account alerts |
| Layering Alerts | TGN fraud alerts |
| Circular Alerts | Money cycle alerts |
| Account View | KYC + Transactions |
| Analytics | Risk metrics |
| Graph View | Network visualization |
| Node Explorer | Relationship analysis |
| Hierarchy View | Branch hierarchy |

---

# 📊 Model Performance

| Model | Metric | Score |
|---------|---------|---------|
| BiLSTM | Accuracy | 93% |
| BiLSTM | Macro F1 | 0.93 |
| TGN | Accuracy | 95% |
| TGN | Recall | 100% |
| TGN | AUC ROC | 0.9811 |

---

# 🎯 Impact

FlowNet helps investigators:

- Detect fraud faster
- Reduce manual investigation effort
- Visualize hidden fund flows
- Generate investigation reports instantly
- Improve AML compliance

---

# 🔮 Future Enhancements

- Real-time Kafka transaction streaming
- Explainable AI (XAI)
- Multi-bank intelligence sharing
- Distributed graph analytics
- Enhanced TGN training coverage
- SAR/STR auto-generation
- Investigator collaboration workspace

---

# 👥 Team Eye_On_You

### Members

- Rounak Sondawale
- Team Eye_On_You

---

# 📜 License

MIT License

---

<p align="center">
Built with ❤️ for iDEA 2.0 Hackathon
</p>
