# 🏦 AML Intelligence System
### AI-Powered Anti-Money Laundering Detection for Indian Banking

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-BiLSTM-orange?logo=tensorflow&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-TGN-red?logo=pytorch&logoColor=white)
![Neo4j](https://img.shields.io/badge/Neo4j-Graph%20DB-green?logo=neo4j&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-REST%20API-teal?logo=fastapi&logoColor=white)
![Supabase](https://img.shields.io/badge/Supabase-Realtime-brightgreen?logo=supabase&logoColor=white)

---

## 📖 What is this?

The **AML Intelligence System** is a real-time, multi-model fraud and money laundering detection platform built for the Indian banking network. It combines **Graph Intelligence**, **Deep Learning**, and **Streaming Detection** to catch financial crime as it happens — not hours later.

The system uses **three complementary detection engines** working in parallel:

| Engine | What it detects | Technology |
|---|---|---|
| 🧠 Bi-LSTM Classifier | Transaction sequence anomalies | TensorFlow / Keras |
| 🕸️ TGN Graph Model | Rapid layering between accounts | PyTorch |
| ⚡ AML Memory Engine | Money cycling & flow preservation | Neo4j + Python |

---

## 🗺️ System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    BANKING DATA LAYER                    │
│   Supabase (PostgreSQL) — Customers, Accounts, Txns      │
└───────────────────────┬─────────────────────────────────┘
                        │  Realtime CDC (sync_to_neo4j.py)
                        ▼
┌─────────────────────────────────────────────────────────┐
│            FINANCIAL INTELLIGENCE GRAPH                  │
│   Neo4j — Center → Region → City → Branch → Account     │
│            └── TRANSACTION relationships ──┘             │
└───────┬──────────────────────┬──────────────────────────┘
        │                      │
        ▼                      ▼
┌───────────────┐    ┌─────────────────────┐
│  Bi-LSTM      │    │  AML Memory Engine  │
│  Sequence     │    │  Cycle Detection    │
│  Classifier   │    │  Flow Tracking      │
└───────┬───────┘    └──────────┬──────────┘
        │                       │
        └──────────┬────────────┘
                   ▼
        ┌─────────────────────┐
        │   FastAPI Server    │
        │  /fraud  endpoint   │
        └─────────────────────┘
```

---

## 🔍 What Fraud Patterns Does it Catch?

### 1. 🧱 Structuring
Deliberately breaking large deposits into smaller amounts just below reporting thresholds (e.g., ₹9,900 repeated vs. ₹10,000 limit).

### 2. 😴 Dormant Account Activation
Accounts with long periods of tiny transactions that suddenly make large withdrawals — a classic money mule pattern.

### 3. ⚡ Velocity Spike
Transaction amounts or frequency that suddenly jump 2–5x above the account's own historical baseline.

### 4. 💤 Sleeping Beauty
An account with 29 small, unremarkable transactions followed by one massive final withdrawal.

### 5. 🔬 Micro + Drain
Tiny test deposits used to validate accounts, followed by a large drain transaction.

### 6. 🔄 Rapid Layering
Money moved quickly across multiple accounts to obscure its origin — detected in real-time via the TGN graph model.

### 7. ♻️ Circular Flow / Cycling
Money flowing A → B → C → ... → A, detected by the Memory Engine's reachability graph.

---

## 🤖 ML Models

### Bidirectional LSTM — Transaction Sequence Classifier
- Input: Sequences of **30 transactions** per account, each with 4 features: `[amount, channel, time_gap, declared_income]`
- Architecture: `BiLSTM → Dropout → Dense (softmax)`
- Trained with class-weighted loss, EarlyStopping, and ReduceLROnPlateau
- Outputs one of **6 fraud labels**: Normal, Structuring, Dormant, Velocity Spike, Sleeping Beauty, Micro+Drain

```
Bi-LSTM Results  (test set = 4,000 samples)
══════════════════════════════════════════════════════
Overall Accuracy : 93%

Class            Precision   Recall   F1-Score   Support
─────────────────────────────────────────────────────
Normal             0.84       0.81      0.83       666
Structuring        0.98       0.99      0.98       666
Dormant            1.00       1.00      1.00       667
Velocity Spike     0.83       0.81      0.82       667
Sleeping Beauty    1.00       1.00      1.00       667
Micro + Drain      0.91       0.95      0.93       667
─────────────────────────────────────────────────────
Macro Avg          0.93       0.93      0.93      4000
══════════════════════════════════════════════════════

Confusion Matrix:
         Nor  Str  Dor  Vel  Slp  Mic
Normal  [540    3    0   90    0   33]
Struct  [  0  659    0    5    0    2]
Dormnt  [  0    0  667    0    0    0]  ← Perfect
VelSpk  [ 87   12    0  542    0   26]
SleepB  [  0    0    0    0  667    0]  ← Perfect
Micro+  [ 16    1    0   16    0  634]
══════════════════════════════════════════════════════
```

> **Dormant** and **Sleeping Beauty** patterns are detected with **100% precision & recall** — the model perfectly learns their distinctive temporal signatures.

### Temporal Graph Network (TGN) — Rapid Layering Detector
Captures the *temporal dynamics* of how money flows across the transaction graph.

```
TGN Results
══════════════════════════════════
AUC-ROC  :  0.9811  ✅
AUC-PR   :  0.9383  ✅
Accuracy :  95%
Recall   :  100%  (zero missed frauds)
Precision:  79%

Confusion Matrix:
  TP = 15   FP = 4
  FN = 0    TN = 56
══════════════════════════════════
```

> **100% Recall** means no actual fraud case was missed — critical for AML compliance.

---

## ⚡ AML Memory Engine

The `aml_memory_engine.py` runs as a **streaming service** that continuously polls Neo4j for new unprocessed transactions and checks them against an in-memory graph.

**How it works:**

1. **Flow Preservation Check** — If account B just received money from A, and now B sends ≥80% of that amount to C, it flags a *suspicious flow preserved* event.
2. **Reachability Graph** — Tracks which accounts can "reach" which others via suspicious flows.
3. **Cycle Detection** — If origin O can reach node X, and X can also reach O, a **money cycle is detected** and a `SuspiciousCycle` node is written back to Neo4j.
4. **Memory Expiry** — Old flow memories expire after a configurable window (default: 24 hours) to prevent false positives.

```
Flow Ratio = outgoing_amount / incoming_amount
If ratio ≥ 0.80 → Suspicious Flow Preserved → Track path
If path closes back to origin → 🚨 CYCLE DETECTED
```

---

## 🕸️ Financial Intelligence Graph (Neo4j)

The graph is structured as a hierarchical banking network:

```
(Center: India Banking Network)
    └── (Region: North/South/East/West)
            └── (City)
                    └── (Branch)
                            └── (Account)
                                    └── [:TRANSACTION] → (Account)
(Person) ──[:OWNS]──► (Account)
```

The graph is **built once** from PostgreSQL via `create_graph.py` and then **kept in sync in real-time** via Supabase CDC (Change Data Capture) using `sync_to_neo4j.py`.

---

## 🗂️ Project Structure

```
IDEA-2.0/
│
├── 🏗️ data/demo-graph-data/             # Graph seeding data
│   ├── code/
│   │   ├── create_graph.py              # One-time Neo4j graph builder from PostgreSQL
│   │   ├── sync_to_neo4j.py            # Realtime Supabase → Neo4j CDC sync
│   │   ├── test_connection.ipynb        # DB connectivity tests
│   │   └── requirements.txt
│   └── data/
│       ├── accounts.csv                 # Bank account records
│       ├── branchs.csv                  # Branch hierarchy data
│       ├── customers.csv                # Customer profiles
│       ├── products.csv                 # Banking products
│       └── transactions.csv             # Transaction history
│
├── 🧠 DL/Categorical LSTM/              # Bi-LSTM sequence classifier
│   ├── Data/                            # Training sequences
│   ├── advanced_fraud_bilstm.h5         # Trained Bi-LSTM model (93% accuracy)
│   ├── fraud_scaler.pkl                 # StandardScaler for inference
│   ├── train_LSTM.ipynb                 # Model training notebook (Colab)
│   ├── test_model_dpy.ipynb             # Live inference with Supabase realtime
│   └── api_server.py                    # FastAPI fraud alert endpoint
│
├── ♻️ circular trip/                    # Money cycle detection engine
│   └── aml_memory_engine.py             # Streaming flow & cycle tracker
│
├── 🔄 rapid layering/                   # TGN graph model
│   ├── code/
│   │   ├── train_tgn_layering.ipynb     # TGN model training (Colab)
│   │   ├── test_dpy.ipynb               # Graph query & realtime tests
│   │   ├── tgn_layering_best.pt         # Best TGN checkpoint (AUC 0.9811)
│   │   └── tgn_results.txt              # Evaluation metrics
│   └── data/                            # Layering-specific dataset
│
├── 🐳 Dockerfile                        # Container build config
├── .dockerignore
├── .env                                 # Environment variables (not committed)
└── .gitignore
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- Neo4j (local or AuraDB)
- Supabase project (PostgreSQL + Realtime enabled)
- Google Colab (recommended for model training)

### Installation

```bash
git clone https://github.com/your-username/IDEA-2.0.git
cd IDEA-2.0
pip install -r requirements.txt
```

### Environment Variables

Create a `.env` file in the project root:

```env
# Neo4j
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_password

# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_anon_key

# PostgreSQL (via Supabase)
DATABASE_URL=postgresql://user:password@host:port/db

# AML Engine Config
POLL_INTERVAL=2           # seconds between polls
FLOW_THRESHOLD=0.80       # suspicious flow ratio
MEMORY_EXPIRY_HOURS=24    # in-memory tracking window
```

### Step-by-Step Setup

**1. Build the Knowledge Graph**
```bash
python create_graph.py
```
This pulls all customers, accounts, branches, and transactions from PostgreSQL and constructs the Neo4j graph.

**2. Start the Realtime Sync**
```bash
python sync_to_neo4j.py
```
Listens to Supabase CDC and mirrors all INSERT/UPDATE/DELETE events to Neo4j in real-time.

**3. Start the AML Memory Engine**
```bash
python aml_memory_engine.py
```
Continuously polls for new transactions, tracks suspicious flows, and writes cycle alerts.

**4. Start the Fraud Alert API**
```bash
uvicorn api_server:app --reload --port 8000
```

---

## 🧪 Training the Models

Both models were trained on Google Colab. Open the notebooks in order:

| Step | Notebook | Purpose |
|------|----------|---------|
| 1 | `LSTM_data_gen.ipynb` | Generate synthetic labeled fraud sequences |
| 2 | `train_LSTM.ipynb` | Train the Bi-LSTM classifier |
| 3 | `train_tgn_layering.ipynb` | Train the TGN layering detector |

The LSTM trainer outputs:
- `advanced_fraud_bilstm.h5` — Keras model
- `fraud_scaler.pkl` — StandardScaler for inference

---

## 🏷️ Fraud Label Reference

| Label | Code | Pattern |
|-------|------|---------|
| Normal | 0 | Legitimate transaction behavior |
| Structuring | 1 | Sub-threshold amount splitting |
| Dormant | 2 | Sudden reactivation after inactivity |
| Velocity Spike | 3 | Rapid increase in transaction frequency/amount |
| Sleeping Beauty | 4 | Low activity → one large final withdrawal |
| Micro + Drain | 5 | Test micropayments followed by large drain |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Graph Database | Neo4j |
| Relational DB | PostgreSQL (via Supabase) |
| Realtime Sync | Supabase Realtime (CDC) |
| Deep Learning | TensorFlow / Keras (Bi-LSTM) |
| Graph ML | PyTorch (TGN) |
| API Server | FastAPI |
| ML Utilities | scikit-learn, joblib, NumPy, pandas |

---

## 📊 Performance Summary

| Model | AUC-ROC | F1 (macro) | Accuracy | Test Samples |
|-------|---------|------------|----------|--------------|
| TGN (Rapid Layering) | **0.9811** | 0.92 | 95% | 75 |
| Bi-LSTM (6-class) | — | **0.93** | **93%** | 4,000 |

**Standout classes:**
- 🟢 Dormant & Sleeping Beauty → **100% Precision + Recall** (perfect detection)
- 🟢 Structuring → **98% Precision / 99% Recall**
- 🟡 Normal & Velocity Spike → slight confusion with each other (most visually similar patterns)

---

## 📄 License

This project is licensed under the MIT License. See `LICENSE` for details.

---

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you would like to change.

---

<p align="center">Built for the <b>iDEA 2.0</b> initiative 🇮🇳</p>
