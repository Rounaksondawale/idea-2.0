# 🔍 FlowNet — AI-Powered Fund Tracking & Fraud Detection

> **iDEA 2.0 Hackathon · PS3 · Team Eye_On_You**  
> *Tracking of Funds within Bank for Fraud Detection*

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-teal?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![Neo4j](https://img.shields.io/badge/Neo4j-5.24-green?logo=neo4j&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.19-orange?logo=tensorflow&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-TGN-red?logo=pytorch&logoColor=white)

---

## 🧭 What is FlowNet?

Banks see individual transactions. Fraudsters move in networks.

FlowNet is a full-stack fund-tracking and fraud detection platform that connects every account in the bank into a live **Neo4j Financial Intelligence Graph**, then runs **three AI engines in parallel** on every transaction — catching fraud patterns that siloed, rule-based systems simply cannot see.

When a cycle is detected or an account is flagged, investigators get a **one-click forensic PDF** — LLM-written, evidence-backed, FIU-IND-ready — in seconds, not weeks.

---

## 🚨 The Problem

India's PSBs lose **₹71,542 Cr annually** to fraud (RBI FY2023-24). The core issue isn't the lack of data — it's that existing systems look at accounts in isolation:

- A 5-hop layering chain across 3 branches looks like 5 normal transactions individually
- Dormant account reactivation, velocity spikes, and micro-test-then-drain patterns are invisible without per-account sequence history
- Circular flows (A → B → C → A) are undetectable without a connected graph view
- By the time a human connects the dots, the money is gone

FlowNet solves all three simultaneously.

---

## 🏗️ Architecture

```
┌────────────────────────────────────────────────────────────┐
│               Supabase  (PostgreSQL + Realtime)             │
│   customers · accounts · branches · transactions · products │
└───────────────────────┬────────────────────────────────────┘
                        │  CDC sync (create_graph / sync)
                        ▼
┌────────────────────────────────────────────────────────────┐
│          Neo4j Financial Intelligence Graph                 │
│  Center → Region → City → Branch → Account                 │
│                └── [:TRANSACTION] ──►  Account             │
└──────────┬────────────────────┬───────────────────────────┘
           │                    │                    │
           ▼                    ▼                    ▼
    ┌────────────┐      ┌─────────────┐     ┌──────────────┐
    │  Bi-LSTM   │      │     TGN     │     │ Cycle Engine │
    │ 6-class    │      │  Layering   │     │ A→B→C→A      │
    │ classifier │      │  detector   │     │ graph walk   │
    └──────┬─────┘      └──────┬──────┘     └──────┬───────┘
           └───────────────────┴───────────────────┘
                               │
                        ┌──────▼──────┐
                        │  FastAPI    │
                        │  Backend   │
                        └──────┬──────┘
                               │
                  ┌────────────▼────────────┐
                  │  React Dashboard (Vite) │
                  │  Alerts · Graph · PDF   │
                  └─────────────────────────┘
```

---

## 🤖 Detection Engines

### 🧠 Bi-LSTM — Transaction Sequence Classifier
Reads the last **30 transactions** per account as a sequence with 4 features (`amount`, `channel_code`, `time_gap`, `declared_income`) and classifies into one of **6 fraud types**:

| Label | Pattern |
|---|---|
| Normal | Legitimate behaviour |
| Structuring | Sub-threshold amount splitting |
| Dormant | Sudden reactivation after long inactivity |
| Velocity Spike | Rapid jump in frequency / amount |
| Sleeping Beauty | Low activity → one large final drain |
| Micro+Drain | Test micropayments → large drain |

**Results:** 93% accuracy on 4,000-sample held-out test set.

### 🕸️ TGN — Temporal Graph Network (Rapid Layering)
Scores individual **transaction edges** using a GRU-based memory model that evolves with every hop. Features: `log_amount`, `hour`, `is_weekend`, `is_fast_channel`, `is_api_channel`.

**Results:** AUC-ROC **0.9811** · **100% recall** (zero missed fraud cases) · 95% accuracy.

### ♻️ Cycle Engine — Circular Flow Detector
Graph walk over the Neo4j transaction network with:
- **Similarity band:** each hop must preserve 80–125% of the incoming amount
- **Time window:** loops closing within 72 hours are flagged as fast
- **Fan-out support:** tracks up to 6 recent incoming flows per node to catch splits (A → B, B → {C, D, E})

Cycles are flagged with the full ordered path, per-hop amounts, timestamps, and similarity score. Detection latency: **< 2 seconds**.

---

## 🖥️ Frontend Screens

| Screen | What it shows |
|---|---|
| **Alerts** | All BiLSTM-flagged accounts with fraud type + confidence |
| **Layering Alerts** | TGN-flagged transactions with layering probability |
| **Circular Alerts** | Detected money cycles with full hop-by-hop path |
| **Account** | Per-account detail: KYC, transaction history, fraud verdict |
| **Account Analytics** | Sparkline, risk badge, flow-vs-income ratio |
| **Graph View** | Interactive force-directed graph of transaction network |
| **Node Explorer** | Drill into any account node and explore its neighbours |
| **Hierarchy** | Centre → Region → City → Branch → Account tree |

Every flagged entity has a **"Generate Report"** button that produces a forensic PDF instantly.

---

## 📄 AI Investigation Reports

One click on any flagged account or cycle generates a **multi-section PDF** powered by GPT-4o-mini:

- Investigation Summary
- Subject Profile (KYC table)
- Detection Methodology
- Structured Findings — each with: observation, pattern match, behavioural anomaly, severity badge, evidence transactions, and investigative lead
- Financial Activity Analysis + KPI grid
- Counterparty Network Analysis
- Risk Determination (Critical / High / Moderate / Low)
- Recommended Investigative Actions
- Exhibit A: Full chronological transaction ledger
- Exhibit B: Raw model output

> If `OPENAI_API_KEY` is not set, all narrative sections fall back gracefully to deterministic templates — the PDF still generates.

---

## 🗂️ Project Structure

```
flownet/
│
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI entrypoint
│   │   ├── config.py               # Env + model constants
│   │   ├── auth.py                 # Clerk JWT verification
│   │   ├── aml/
│   │   │   └── cycle_engine.py     # Circular flow detection
│   │   ├── ml/
│   │   │   ├── model_runner.py     # BiLSTM inference
│   │   │   ├── tgn_runner.py       # TGN inference
│   │   │   ├── advanced_fraud_bilstm.h5
│   │   │   ├── fraud_scaler.pkl
│   │   │   └── tgn_layering.pt
│   │   ├── routers/
│   │   │   ├── predictions.py      # GET /predictions
│   │   │   ├── accounts.py         # GET /accounts
│   │   │   ├── graph.py            # GET /graph
│   │   │   ├── layering.py         # GET /layering
│   │   │   ├── reports.py          # POST /reports/*  (PDF generation)
│   │   │   ├── explore.py          # GET /explore
│   │   │   ├── stats.py            # GET /stats
│   │   │   └── transactions.py     # GET /transactions
│   │   ├── reports/
│   │   │   └── fiu_report.py       # Forensic PDF builder (ReportLab)
│   │   └── db/
│   │       ├── neo4j_client.py
│   │       └── supabase_client.py
│   └── requirements.txt
│
└── frontend/
    ├── src/
    │   ├── screens/                # All 9 dashboard screens
    │   ├── components/             # Card, Sidebar, ForceGraph, etc.
    │   ├── hooks/                  # Data-fetching hooks
    │   └── lib/
    │       ├── api.ts              # Typed API client
    │       ├── fraudTypes.ts       # Label/colour mapping
    │       └── downloadReport.ts   # PDF download trigger
    └── package.json
```

---

## ⚙️ Prerequisites

| Tool | Version |
|---|---|
| Python | 3.10+ |
| Node.js | 18+ |
| Neo4j | 5.x (AuraDB free tier works) |
| Supabase | Any project with PostgreSQL + Realtime enabled |
| Clerk | Free account for auth |
| OpenAI | Optional — only for LLM narrative in reports |

---

## 🚀 Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/your-username/flownet.git
cd flownet
```

### 2. Set up the backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create `backend/.env`:

```env
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_anon_key
DATABASE_URL=postgresql://user:password@host:5432/postgres

# Neo4j
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_password
NEO4J_DATABASE=neo4j

# Clerk (auth)
CLERK_SECRET_KEY=sk_test_...
CLERK_JWKS_URL=https://your-clerk-domain.clerk.accounts.dev/.well-known/jwks.json

# Optional — LLM-powered report narratives
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini

# CORS
FRONTEND_ORIGIN=http://localhost:5173
```

Start the API:

```bash
uvicorn app.main:app --reload --port 8000
```

API docs available at: `http://localhost:8000/docs`

### 3. Set up the frontend

```bash
cd frontend
npm install
```

Create `frontend/.env`:

```env
VITE_API_BASE=http://localhost:8000
VITE_CLERK_PUBLISHABLE_KEY=pk_test_...
```

Start the dev server:

```bash
npm run dev
# → http://localhost:5173
```

### 4. Seed the Neo4j graph

After populating Supabase with transaction data, run the graph builder from the AML project (or your own seeder):

```bash
# From the AML project data layer
python data/demo-graph-data/code/create_graph.py
```

This builds: `Center → Region → City → Branch → Account` nodes with `[:TRANSACTION]` edges.

---

## 📦 Dependencies

### Backend (`requirements.txt`)

| Package | Version | Purpose |
|---|---|---|
| `fastapi` | 0.115.0 | REST API framework |
| `uvicorn[standard]` | 0.30.6 | ASGI server |
| `neo4j` | 5.24.0 | Graph database driver |
| `supabase` | 2.7.4 | Realtime PostgreSQL client |
| `tensorflow` | 2.19.0 | Bi-LSTM model inference |
| `keras` | 3.10.0 | Model loading (`.h5`) |
| `torch` | (install separately) | TGN model inference (`.pt`) |
| `scikit-learn` | 1.5.1 | StandardScaler for TGN features |
| `joblib` | 1.4.2 | Loading `fraud_scaler.pkl` |
| `numpy` | 1.26.4 | Feature engineering |
| `reportlab` | (install separately) | Forensic PDF generation |
| `openai` | (install separately) | LLM narrative in reports (optional) |
| `python-dotenv` | 1.0.1 | `.env` loading |
| `PyJWT` | 2.9.0 | Clerk JWT verification |

> **Note:** `torch`, `reportlab`, and `openai` are not in `requirements.txt` — install manually if needed:
> ```bash
> pip install torch reportlab openai
> ```

### Frontend (`package.json`)

| Package | Purpose |
|---|---|
| `react` + `react-dom` | UI framework |
| `@clerk/clerk-react` | Authentication |
| `vite` | Build tool + dev server |
| `tailwindcss` | Utility-first styling |
| `d3` / force-graph library | Interactive transaction graph |

---

## 🗄️ Sample Data

The graph expects the following tables in Supabase:

**`customers`** — `customer_id`, `full_name`, `declared_income`, `occupation`, `customer_since`

**`accounts`** — `account_id`, `branch_id`, `product_id`, `account_type`, `customer_id`, `created_date`, `status`

**`branchs`** — `branch_id`, `branch_name`, `city`, `region`

**`products`** — `product_id`, `product_name`, `product_type`

**`transactions`** — `transaction_id`, `from_account_id`, `to_account_id`, `amount`, `transaction_type`, `timestamp`, `channel`, `transaction_direction`

A minimal working dataset for testing:
- **5 branches** across 2 regions
- **20–50 customers** with varying declared incomes and occupations
- **500+ transactions** with a mix of channels (`UPI`, `NEFT`, `RTGS`, `IMPS`, `ATM`, `MOBILE`)
- At least **1 seeded fraud scenario** per type (structuring sequence, a 3-hop cycle, a rapid layering chain) so the detection engines have something to catch

> The Bi-LSTM requires a minimum of **30 transactions per account** to produce a confident prediction. Accounts with fewer transactions will return `null` from the model runner.

---

## ⚠️ Known Limitations

**TGN scope is fixed at 80 accounts**
The `tgn_layering.pt` checkpoint was trained on a fixed set of 80 account IDs. Transactions where either endpoint falls outside this trained `id_map` are marked `unscored` and skipped — never faked. To extend coverage, retrain `train_tgn_layering.ipynb` on a larger dataset and replace the `.pt` file.

**Bi-LSTM needs 30+ transactions per account**
Accounts with fewer than 30 transactions are zero-padded. Predictions on sparse accounts may be unreliable — check `txn_count` in the model response before acting on a verdict.

**Cycle Engine is read-only and on-demand**
The cycle engine runs a full graph scan every time the `/circular-alerts` screen loads. For large graphs (10k+ transactions) this scan can be slow. There is no background indexing or caching of cycle results between requests.

**BRANCH channel not encoded**
The `CHANNEL_MAP` in `config.py` does not include `"BRANCH"`. Real transactions with `channel = "BRANCH"` fall back to code `0` (ATM) during BiLSTM inference. This is a faithful reproduction of the original notebook behaviour, but may slightly affect predictions on branch-heavy accounts.

**LLM reports require a valid OpenAI key**
Without `OPENAI_API_KEY`, all narrative sections (Summary, Methodology, Findings, Risk Determination) fall back to deterministic templates. The PDF still generates, but findings are not populated — only aggregate KPIs and the transaction ledger appear.

**No background streaming / CDC in this repo**
The `sync_to_neo4j.py` Supabase CDC sync is maintained in a separate process (not part of the FlowNet server). The Neo4j graph reflects the state at last seeding unless the sync process is also running.

**Auth requires Clerk setup**
The frontend will show only the login screen without valid `VITE_CLERK_PUBLISHABLE_KEY` and `CLERK_SECRET_KEY` env vars. There is no unauthenticated demo mode.

---

## 📊 Model Performance

| Model | Metric | Score |
|---|---|---|
| Bi-LSTM (6-class) | Accuracy | **93%** |
| Bi-LSTM | Macro F1 | **0.93** |
| Bi-LSTM | Dormant class F1 | **1.00** (perfect) |
| Bi-LSTM | Sleeping Beauty F1 | **1.00** (perfect) |
| TGN (Layering) | AUC-ROC | **0.9811** |
| TGN | Recall | **100%** (zero missed) |
| TGN | Accuracy | **95%** |

---

## 📄 License

MIT License — see `LICENSE` for details.

---

<p align="center">
  Built for <b>iDEA 2.0 Hackathon</b> by <b>Team Eye_On_You</b> 👁️
</p>
