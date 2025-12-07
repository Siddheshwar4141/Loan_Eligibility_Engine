# 🚀 Loan Eligibility Engine (FastAPI + React + n8n + Gemini)

This project is a fully automated **Loan Eligibility Engine** that:

✔️ Ingests bulk user data (CSV)  
✔️ Crawls loan products from public websites  
✔️ Matches users with eligible loans  
✔️ Optimizes matching using multi-stage filtering + Gemini AI  
✔️ Sends personalized loan recommendation emails  

---

### 🏗️ **Tech Stack**

| Component | Technology |
|-----------|------------|
| Backend | FastAPI (Python) + Serverless + PostgreSQL |
| UI | React (Vite) |
| Workflow Automation | Self-Hosted **n8n (Docker Compose)** |
| Cloud | AWS (Lambda, RDS, SES) |
| AI | Google **Gemini Free Tier** |
| Messaging | SES SMTP via n8n |

---

## 🌐 System Architecture

```text
+------------------+        +---------------------------+
| React CSV Upload | -----> | FastAPI (AWS Lambda)      |
| (Vite Frontend)  |        | Parses + Stores Users     |
+------------------+        +---------------------------+
                                   |
                                   v
                          +-------------------+
                          | PostgreSQL (RDS)  |
                          +-------------------+
                                   |
                       Webhook ↙              ↘ SQL Queries
                                v                v
                    +----------------------------------------+
                    |  n8n Workflows (Docker Compose)        |
                    |  A: Crawl Loan Products                |
                    |  B: Matching + Gemini AI Scoring       |
                    |  C: Email Notification (AWS SES)       |
                    +----------------------------------------+
```

---

## 📁 Project Structure

```plaintext
loan-eligibility-engine/
│
├── backend/                # FastAPI backend
│   ├── app/
│   │   ├── main.py         # API routes
│   │   ├── models.py       # DB Models
│   │   ├── schemas.py      # Pydantic Schemas
│   │   ├── config.py       # Environment settings
│   │   └── database.py     # SQLAlchemy + Postgres connection
│   ├── requirements.txt
│   ├── serverless.yml      # AWS deployment config
│   └── db_schema.sql       # Database tables
│
├── frontend/               # React (Vite) CSV Upload UI
│
├── n8n/                    # Docker Compose for n8n
│
└── workflows/              # JSON exports of 3 workflows
```

---

## 🛠️ Backend Setup (Local)

### 1. Install Dependencies

```bash
cd backend
python -m venv .venv
source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Set Environment Variables

```bash
export DATABASE_URL="postgresql+psycopg2://USER:PASS@localhost:5432/loan_engine"
export N8N_MATCHING_WEBHOOK_URL="http://localhost:5678/webhook/users-csv-processed"
```

### 3. Run Backend

```bash
uvicorn app.main:app --reload --port 8000
```

---

## 🖥️ Frontend Setup (React)

```bash
cd frontend
npm install
npm run dev
```

Create `.env` file in `frontend/`:

```
VITE_API_BASE_URL=http://localhost:8000
```

---

## 🤖 n8n Setup

### 1. Run n8n with Docker

```bash
cd n8n
docker compose up -d
```

### 2. Import Workflows

Go to: **http://localhost:5678**

Import these JSON files from `workflows/`:

| Workflow | Purpose |
|----------|----------|
| Workflow A | Crawl loan products |
| Workflow B | Pre-filter + Gemini scoring + store matches |
| Workflow C | Send SES email notifications |

### 3. Configure Connections

#### PostgreSQL Node:
- Host: your DB
- Database: `loan_engine`

#### Gemini Node (HTTP Request):
Add header:
```
x-goog-api-key: YOUR_GEMINI_API_KEY
```

#### SES Node:
```
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
```

---

## ✨ Multi-Stage Matching Strategy (Optimization Task)

| Stage | Technique | Purpose |
|-------|-----------|---------|
| 1️⃣ SQL Filtering | Compare income, credit score, age range | Remove non-eligible pairs FAST |
| 2️⃣ Rule-Based Scoring | Code node in n8n | Rank product suitability |
| 3️⃣ Gemini Scoring | Only top N results | Add qualitative scoring |
| 4️⃣ Thresholding | Save only strong matches | Save compute + storage |

> This avoids using AI on every record → **reduces cost & increases speed**.

---

## 📬 Email Notification Flow (Workflow C)

- Runs after matching
- Groups matches per user
- Sends personalized emails via SES
- Email Example:

```text
Hello John,
You are eligible for:

- HDFC Personal Loan (11.5%)
- SBI Quick Loan (10.75%)
```

---

## 📦 Deploy Backend to AWS (Lambda)

```bash
cd backend
npm install -g serverless
serverless plugin install -n serverless-python-requirements
serverless deploy
```

Store backend secrets in **AWS SSM Parameter Store**:

| Key | Value |
|-----|-------|
| `/loan-engine/DATABASE_URL` | PostgreSQL URL |
| `/loan-engine/N8N_MATCHING_WEBHOOK_URL` | n8n Webhook URL |


---


### 📝 License

🛑 Private repository — for internship evaluation purposes only.

---

### 🤝 Credits

Developed using:
🔹 FastAPI  
🔹 n8n  
🔹 PostgreSQL  
🔹 AWS  
🔹 Gemini AI  
