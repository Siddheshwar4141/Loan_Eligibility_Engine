# Loan Eligibility Engine (Backend SDE Intern Assignment)

This repository contains a reference implementation of an automated **Loan Eligibility Engine** built with:

- **Backend:** Python + FastAPI, deployed to AWS Lambda via Serverless Framework  
- **Database:** Amazon RDS for PostgreSQL  
- **Workflow Engine:** Self-hosted **n8n** (Docker Compose)  
- **AI:** Google Gemini Free Tier (used in an optional scoring step)  
- **UI:** Minimal React SPA (CSV upload page)

The system ingests user data from a CSV file, discovers personal loan products, matches users to eligible loans, and notifies them by email.

---

## 1. High-Level Architecture

```text
+-------------------+          +-----------------------+
|  React UI (Vite)  |  HTTPS   |  FastAPI on AWS       |
|  CSV Upload Page  +--------->+  (API Gateway +       |
+-------------------+          |   Lambda via Mangum)  |
                               +-----------+-----------+
                                           |
                                           | SQLAlchemy
                                           v
                               +-----------------------+
                               |  Amazon RDS          |
                               |  PostgreSQL          |
                               +-----------+----------+
                                           |
                                           | JDBC / Postgres node
                                           v
+-------------------+          +-----------------------+
|  n8n Workflow A   |<---------+  n8n Workflow B/C     |
|  Product Crawl    |  Webhook |  Matching + Email     |
+-------------------+          +-----------------------+

Gemini is called from Workflow B to optionally refine a numeric pre-filter.
SES is used from Workflow C to send emails to matched users.
```

The original problem description is provided in the assignment PDF.
This implementation keeps the logic modular so you can extend or swap components.

---

## 2. Backend (FastAPI + Lambda)

### 2.1 Local Development

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Set environment for local dev (example)
export DATABASE_URL="postgresql+psycopg2://loan_user:loan_password@localhost:5432/loan_engine"
export N8N_MATCHING_WEBHOOK_URL="http://localhost:5678/webhook/users-csv-processed"

# Run API
uvicorn app.main:app --reload --port 8000
```

The main endpoint:

- `POST /upload-users`  
  - Accepts a CSV file as `multipart/form-data` (field: `file`)  
  - Parses and persists records into `users` table  
  - Triggers the n8n webhook (Workflow B) after successful commit  

Expected CSV columns:

```text
user_id, email, monthly_income, credit_score, employment_status, age
```

### 2.2 Deploying to AWS with Serverless

Prerequisites:

- Node.js + npm
- Serverless Framework CLI
- AWS account + credentials
- RDS PostgreSQL instance already created (or extend `serverless.yml` to create it)

Steps:

```bash
cd backend
npm install serverless -g           # if not installed
serverless plugin install -n serverless-python-requirements

# Make sure DATABASE_URL and N8N_MATCHING_WEBHOOK_URL are stored in SSM:
# /loan-engine/DATABASE_URL
# /loan-engine/N8N_MATCHING_WEBHOOK_URL

serverless deploy
```

The FastAPI app is wrapped using **Mangum** (`lambda_handler.py`) so it can run inside AWS Lambda behind HTTP API Gateway.

---

## 3. Database Schema

A reference schema is included at `backend/db_schema.sql`. Key tables:

- `users` – ingested user data
- `loan_products` – discovered loan products from public websites
- `matches` – many-to-many mapping of users to eligible products, with a numeric score

Apply schema to RDS or a local Postgres instance:

```bash
psql -h <host> -U <user> -d loan_engine -f backend/db_schema.sql
```

---

## 4. n8n Workflows

The `workflows/` folder contains JSON exports for three workflows:

1. `workflow_a_loan_product_discovery.json` – **Workflow A – Loan Product Discovery**
   - Triggered daily via Cron
   - Fetches HTML from 1+ public websites using HTTP Request nodes
   - Parses pages in a Code node and emits structured `loan_products`
   - Writes products into PostgreSQL with an UPSERT-style query

2. `workflow_b_user_loan_matching.json` – **Workflow B – User–Loan Matching**
   - Triggered via a **Webhook** (`/users-csv-processed`)
   - Pulls user records and loan products from PostgreSQL
   - Applies a **numeric pre-filter** in a Code node (income, credit score, age range)
   - (Optional) Calls **Google Gemini** via HTTP Request to refine a `match_score`
   - Writes final matches into `matches` table

3. `workflow_c_user_notification.json` – **Workflow C – User Notification**
   - Runs on a schedule after matching is complete
   - Joins `matches`, `users`, and `loan_products` to assemble per-user summaries
   - Groups matches per user using a Code node
   - Sends personalized emails with AWS SES node

### 4.1 Running n8n via Docker Compose

```bash
cd n8n
cp .env.example .env   # create your env file if desired
docker compose up -d
```

Then open `http://localhost:5678` in the browser and import the JSON workflows.

Configure:

- Postgres credentials for your **loan_engine** database
- AWS SES credentials
- Gemini API key as a header (e.g. `x-goog-api-key`)

---

## 5. Frontend (React + Vite)

The frontend is intentionally minimal – a single page UI to upload a CSV and display the result.

### 5.1 Local Development

```bash
cd frontend
npm install
npm run dev
```

Create a `.env` file in the `frontend` directory to point the UI at the backend:

```bash
VITE_API_BASE_URL=http://localhost:8000
```

Open the dev server (default: `http://localhost:5173`) and:

1. Choose the `user.csv` file.
2. Click **Upload & Process**.
3. Check the status message and watch n8n for the triggered workflow.

### 5.2 Build for Production

```bash
cd frontend
npm run build
npm run preview
```

You can host the built assets (`dist/`) on any static site hosting platform (S3 + CloudFront, Netlify, etc.).

---

## 6. Design Decisions & Optimization Strategy

### 6.1 Event-Driven Ingestion

- The CSV upload endpoint only handles:
  - File validation
  - Parsing
  - Bulk insert into PostgreSQL
  - Lightweight webhook call to n8n
- This keeps the Lambda execution time predictable and avoids large payload issues.

For very large files, this can be extended to:

- Upload CSV to S3 from the UI
- Trigger a Lambda on `s3:ObjectCreated` to parse and write to RDS
- Notify n8n only after ingestion is complete

### 6.2 Multi-Stage Matching Pipeline (Optimization Treasure Hunt)

To avoid calling Gemini for every possible user–product pair:

1. **SQL Pre-filter (Cheap)**
   - Filter by:
     - `monthly_income >= min_monthly_income`
     - `credit_score >= min_credit_score`
     - `age BETWEEN min_age AND max_age`
   - This step removes obviously ineligible combinations.

2. **Rule-based Scoring (Cheap)**
   - In a Code node, assign a base score:
     - + weight for higher income than minimum
     - + weight for better credit score
     - + bonus if employment status is preferred

3. **Gemini Refinement (Expensive, Optional)**
   - Only for top-N candidates per user (e.g. the best 3 products)
   - Send a short JSON or text prompt to Gemini (via HTTP Request)
   - Let Gemini adjust or confirm a final `match_score` based on qualitative traits

4. **Thresholding**
   - Persist only matches whose score exceeds a threshold.
   - This keeps the `matches` table small and focused.

### 6.3 Simplicity & Extensibility

- The FastAPI app is intentionally small and focused.
- Most business logic lives in n8n to keep things low-code and visible for non-developers.
- You can add:
  - Audit logging (another table)
  - Retry logic in workflows
  - Additional AI checks without touching core backend code.

---

## 7. How to Demonstrate the System

For the recorded video (5–10 minutes):

1. **Show the Architecture Diagram** (you can reuse or redraw the text diagram above).
2. **Backend Tour**
   - Walk through `app/main.py`, `app/models.py`, and `db_schema.sql`.
3. **n8n Workflows**
   - Open each workflow in the n8n UI.
   - Explain how data flows from users → products → matches → emails.
4. **End-to-End Demo**
   - Start n8n + backend + frontend.
   - Upload `user.csv` via UI.
   - Show the matching workflow firing in n8n.
   - Show new rows in `matches` table.
   - Show one received email from SES in your inbox.

---

## 8. Next Steps & Improvements

- Add authentication to the UI (simple admin login).
- Add an API endpoint to list matches for a given user.
- Add error monitoring (CloudWatch logs + alarms).
- Harden the crawlers using a real HTML parser (e.g. `selectolax`, `BeautifulSoup`) and better selectors.

---

This codebase is intentionally written in a clear, original way so you can understand, modify, and present it as part of your backend SDE intern work.
