# GrowthMind AI
### Agentic AI-Powered E-Commerce Growth Intelligence Platform

[![Python](https://img.shields.io/badge/Python-backend-blue?logo=python)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React-61DAFB?logo=react)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/Language-TypeScript-3178C6?logo=typescript)](https://www.typescriptlang.org/)
[![Vite](https://img.shields.io/badge/Build-Vite-646CFF?logo=vite)](https://vite.dev/)
[![XGBoost](https://img.shields.io/badge/ML-XGBoost-EC6B23)](https://xgboost.readthedocs.io/)
[![LangGraph](https://img.shields.io/badge/Workflow-LangGraph-1C3C3C)](https://langchain-ai.github.io/langgraph/)
[![Supabase](https://img.shields.io/badge/Auth-Supabase-3FCF8E?logo=supabase)](https://supabase.com/)

> **Turn e-commerce customer, transaction, session, and campaign data into actionable growth intelligence.**

GrowthMind AI is a full-stack analytics application that combines a React dashboard, a FastAPI service layer, saved XGBoost prediction models, data-driven customer and marketing analytics, a LangGraph workflow, and an Ollama-powered chat interface. It brings customer intelligence, purchase propensity, churn-risk proxy scoring, historical CLV, revenue analysis, growth recommendations, and scenario simulation into one application.

> **Repository inspection note:** This README is based on the supplied `GrowthMind-AI-Source.zip` source snapshot. The archive contains application code and six model artifact files, but it does **not** contain the `data/` directory or the CSV datasets expected by the backend. Consequently, dataset row counts, column counts, live API responses, and end-to-end runtime behavior could not be independently validated from this archive.
>
> **GitHub publication note:** At the time of inspection, the public GitHub repository page displayed only a `README.md` file (one commit) in its visible file listing, while the supplied ZIP contained the full application source tree. The installation commands below assume that the full source tree is committed/pushed to the repository. Until then, cloning the public repository alone will not provide the backend/frontend files shown in this document. Features below are described from their code paths, not as a claim that the application has been deployed or tested in a live environment.

---

## Contents

- [Project overview](#-project-overview)
- [Features and implementation status](#-features-and-implementation-status)
- [Technology stack](#-technology-stack)
- [System architecture](#-system-architecture)
- [Data and datasets](#-data-and-datasets)
- [Machine learning models](#-machine-learning-models)
- [Agentic AI and workflows](#-agentic-ai-and-workflows)
- [Repository structure](#-repository-structure)
- [Installation and local setup](#-installation-and-local-setup)
- [Environment variables and configuration](#-environment-variables-and-configuration)
- [API reference](#-api-reference)
- [Saved model artifacts](#-saved-model-artifacts)
- [Screenshots and demo](#-screenshots-and-demo)
- [Deployment considerations](#-deployment-considerations)
- [Testing and validation](#-testing-and-validation)
- [Security notes](#-security-notes)
- [Limitations and roadmap](#-limitations-and-roadmap)
- [Author](#-author)

---

## 🚀 Project overview

### The problem

E-commerce businesses generate data across customer profiles, browsing sessions, orders, and marketing campaigns. When these sources are examined independently, it can be difficult to form a consistent view of customer value, purchase behavior, inactivity risk, campaign performance, and revenue trends.

GrowthMind AI brings several of these analytical workflows together. It provides a dashboard-oriented interface for exploring customer and business metrics, calls pre-trained machine-learning models for purchase and churn-proxy predictions, and exposes additional analytics and workflow services through a versioned REST API.

### Why this project was developed

The project demonstrates how a practical business-intelligence application can combine:

- Full-stack application development with React, TypeScript, and FastAPI.
- Tabular data preparation and feature engineering with Pandas and NumPy.
- Reusable model inference with saved XGBoost models and fitted preprocessing pipelines.
- Customer segmentation, historical value analysis, and campaign analytics.
- A sequential multi-step workflow orchestrated with LangGraph.
- Local LLM interaction through Ollama and Qwen3:4b.
- Authentication and account approval checks through Supabase Auth and a `profiles` table.

### Main objectives

1. Present customer, sales, marketing, and revenue information through a unified dashboard.
2. Make purchase-propensity and inactivity-proxy predictions available through API-backed UI workflows.
3. Convert historical business data into customer segments, recommendations, reports, and scenario estimates.
4. Demonstrate an observable multi-agent-style workflow and an LLM chat interface.
5. Provide a modular codebase that can be extended with stronger evaluation, data infrastructure, and deployment configuration.

### Potential business applications

- Prioritizing customers for retention or engagement review.
- Understanding customer tiers and purchase history.
- Exploring historical customer value and repeat-purchase behavior.
- Reviewing campaign budgets and campaign-level performance.
- Comparing historical revenue with a simple seasonal baseline.
- Exploring hypothetical changes in customer growth, repeat purchasing, and average order value.

These are decision-support use cases. The predictions and scenario outputs should not be interpreted as guaranteed customer behavior or guaranteed financial outcomes.

---

## ✨ Features and implementation status

The status labels below reflect the source snapshot:

- **Implemented in code** — a corresponding UI and/or backend implementation is present.
- **Partially implemented / data-dependent** — code exists, but operation depends on external datasets, local services, configuration, or an unverified integration.
- **Not verified** — the supplied source does not establish a working end-to-end feature or production deployment.

| Feature | What it does | Implementation details | Status |
|---|---|---|---|
| Executive Dashboard | Displays headline KPIs, recent monthly revenue, customer tiers, and historical purchase rate. | React dashboard calls `GET /api/v1/dashboard/summary`; backend reads `customers.csv`, `transactions.csv`, and `train.csv`. | Implemented in code; data-dependent |
| Customer Analytics / Customer 360 | Looks up a customer profile, purchase summary, and up to 10 recent transactions. | `GET /api/v1/customers/list` and `GET /api/v1/customers/{customer_id}`; Pandas aggregation. | Implemented in code; data-dependent |
| Customer Segmentation | Groups customers using the segmentation service and returns segment summaries. | `customer_segmentation_service.py`; `GET /api/v1/growth/segments`; results cached per backend process. | Implemented in code; data-dependent |
| Customer Lifetime Value | Calculates historical customer spend and summary statistics. | CLV is defined in code as `historical_clv = total_spent`; `GET /api/v1/clv/analytics`. | Implemented in code; historical metric only |
| Purchase Prediction | Scores a customer feature record with a saved binary XGBoost classifier. | Fitted preprocessing pipeline + XGBoost model; `GET /purchase/defaults`, `POST /purchase/predict`; frontend prediction form. | Implemented in code; model artifacts included |
| Customer Churn Prediction | Scores churn-proxy risk using a historical snapshot feature builder or supplied feature values. | XGBoost classifier, fitted preprocessor, 0.6 threshold in metadata; `POST /churn/predict` and customer-specific route. | Implemented in code; proxy target caveat applies |
| Revenue Forecasting | Returns six monthly seasonal-naive revenue estimates. | `revenue_service.py` repeats the corresponding month from the prior year; `GET /revenue/forecast`. | Implemented in code; fixed historical forecast window |
| Sales Analytics | Returns dashboard KPIs, monthly revenue, and customer-tier distribution. | `GET /sales/analytics`, backed by dashboard summary service. | Implemented in code; data-dependent |
| Marketing Analytics | Loads campaign data and computes campaign analytics. | `marketing_service.py`; `GET /marketing/analytics`. | Implemented in code; data-dependent |
| AI Growth Chat | Sends a message and recent conversation history to a local Ollama model. | `chat_service.py` calls `http://localhost:11434/api/chat` with `qwen3:4b`; `POST /chat/`. | Implemented in code; requires local Ollama |
| Agent Activity Monitoring | Shows recent tracked API and workflow/agent events. | JSON Lines event store at `artifacts/activity_events.jsonl`; `GET /agents/activity`. | Implemented in code; event history is local-file based |
| Growth Recommendations | Produces recommendations from the growth analytics and segmentation services. | `growth_recommendation_service.py`; `GET /growth/recommendations`; cached in process. | Implemented in code; data-dependent |
| Growth Simulation | Estimates a scenario from customer growth, retention-improvement, and AOV percentage inputs. | `POST /growth/simulate`; inputs are constrained by Pydantic fields. Service comments explicitly distinguish historical behavior metrics from forecasts. | Implemented in code; scenario estimate, not forecast |
| Growth Reports | Generates a downloadable PDF business report. | ReportLab-based `growth_report_service.py`; `GET /growth/report`. | Implemented in code; data-dependent |
| Supabase Authentication | Supports email or SMS OTP sign-in/registration, profile retrieval, role checks, and approval gating. | Supabase JS client; `profiles` table; `submit_employee_registration` RPC used during registration. | Frontend integration implemented; Supabase schema/RPC configuration not included |

### Important interpretation notes

- The UI includes an **Agent Activity** page and the backend has a real LangGraph workflow. However, the workflow's nodes call existing analytics/model services; they are not separate autonomous LLM agents.
- `Customer Intelligence Agent` currently records dashboard KPI insights as its operation. It does not independently invoke an LLM.
- The purchase and churn prediction APIs require the raw features expected by the fitted preprocessing pipelines. The customer-specific churn route builds features from source CSVs.
- The churn target is explicitly named `churn_proxy_90d`. The metadata defines it as no session and no transaction during a future 90-day window. It is an inactivity-derived proxy, not verified ground-truth churn.
- Revenue forecasting is a seasonal-naive baseline with a fixed training end of August 2024 and a six-month forecast window beginning September 2024. It is not a rolling forecast relative to the current date.
- CLV is historical spend, not a predictive lifetime-value model.
- Supabase authentication depends on a configured Supabase project and database-side profile/registration setup not included in the source archive.

---

## 🧰 Technology stack

### Frontend

| Technology | Purpose in this project |
|---|---|
| React 19 | Component-based user interface. |
| TypeScript 6 | Static typing for application components and API response shapes. |
| Vite 8 | Development server and production build tooling. |
| Tailwind CSS 4 | Utility-first styling; integrated through the Vite plugin. |
| Axios | HTTP requests to the FastAPI API. |
| React Router DOM 7 | Client-side routing dependency. |
| Recharts 3 | Charts and data visualization. |
| Lucide React | Icon components. |
| `@xyflow/react` | Node/edge-based flow visualization dependency. |
| `@supabase/supabase-js` | Supabase authentication and profile/RPC access. |

### Backend

| Technology | Purpose in this project |
|---|---|
| Python | Backend and data/ML service implementation. |
| FastAPI | REST API routing and application server. |
| Uvicorn | ASGI development/runtime server. |
| Pydantic 2 | Request validation and typed request models. |
| Pandas | CSV loading, cleaning, joining, grouping, and feature aggregation. |
| NumPy / SciPy | Numerical computing dependencies. |
| Joblib | Loading fitted preprocessing pipelines. |
| ReportLab | PDF growth report generation. |
| SQLAlchemy / psycopg | Present in the dependency list; direct application use as a database persistence layer was not established in the inspected routes/services. |

### Machine learning and data processing

| Technology / method | Verified use |
|---|---|
| XGBoost | Saved purchase and churn-proxy classifiers. |
| Scikit-learn | Fitted preprocessing pipelines are serialized with Joblib; the exact transformer composition is stored in those artifacts. |
| Feature engineering | Customer profile, session, transaction, campaign, geography, tenure, recency, and aggregate features are assembled in `feature_builder.py`. |
| Data preprocessing | Numeric coercion, date parsing, boolean normalization, missing-value filling, and fitted transformations. |
| Seasonal-naive forecasting | Revenue baseline that uses the same calendar month from the preceding year. |
| Customer segmentation | Dedicated Pandas-based segmentation service. |

### Agentic AI and LLM

| Technology | Purpose |
|---|---|
| LangGraph | Defines and invokes the sequential `GrowthMindState` workflow graph. |
| Ollama | Local HTTP model runtime used by the chat service. |
| Qwen3:4b | Model name sent to Ollama for AI Growth Chat. |
| LangChain / LangGraph packages | Workflow and model-integration dependencies in `requirements.txt`; the chat service itself sends an HTTP request directly to Ollama. |

### Database and authentication

- **Supabase Auth** is used by the frontend for email and SMS OTP flows.
- The frontend reads a `profiles` table with `user_id`, `full_name`, `email`, `phone`, `role`, and `approval_status`.
- Registration calls the Supabase RPC function `submit_employee_registration` with `p_full_name`.
- The source archive does not include Supabase SQL migrations, RLS policies, table definitions, or the RPC implementation.
- PostgreSQL is not documented here as an application-owned operational database: although database-related Python packages and helper scripts are present, the inspected analytics services read CSV files.

---

## 🏗️ System architecture

### High-level architecture

```mermaid
flowchart TD
    U[User] --> FE[React + TypeScript + Vite]
    FE --> AUTH[Supabase Auth]
    FE --> API[FastAPI REST API]
    AUTH --> PROF[(Supabase profiles / registration RPC)]
    API --> ROUTES[API v1 routers]
    ROUTES --> SERVICES[Backend service layer]
    SERVICES --> CSV[(Project CSV data)]
    SERVICES --> PRE[Saved preprocessing pipelines]
    PRE --> XGB[Saved XGBoost models]
    SERVICES --> LG[LangGraph workflow]
    LG --> TRACK[Activity tracker]
    SERVICES --> OLLAMA[Local Ollama API]
    OLLAMA --> QWEN[Qwen3:4b]
    SERVICES --> PDF[ReportLab PDF]
    XGB --> RESP[JSON API response]
    CSV --> RESP
    LG --> RESP
    QWEN --> RESP
    PDF --> RESP
    RESP --> FE
```

### Frontend architecture

- `frontend/src/main.tsx` mounts the React application and authentication provider.
- `AuthContext.tsx` maintains the Supabase session and retrieves the authenticated user's profile.
- `AuthGate.tsx` gates dashboard access based on profile existence, approval status, and role.
- `App.tsx` contains the main dashboard shell, navigation, executive dashboard, and purchase prediction UI.
- `ConnectedAnalyticsPages.tsx` contains the connected analytics pages, including CLV, revenue, sales, marketing, segmentation, recommendations, simulation, report generation, chat, customer lookup, churn prediction, and agent activity.
- Both main UI files currently define the API base URL as `http://127.0.0.1:8000/api/v1`.

### Backend architecture

- `backend/app/main.py` creates the FastAPI application, configures CORS, includes routers under `/api/v1`, exposes health/dashboard routes, and records API activity through middleware.
- `backend/app/api/v1/` contains route definitions and request validation.
- `backend/app/services/` contains business logic, data loading, feature construction, model inference, reporting, chat, and workflow orchestration.
- `backend/app/schemas/` exists but contains no application schema modules in the supplied snapshot.
- Model services load artifacts from `artifacts/models/` when their service modules are imported.

### ML inference flow

```mermaid
flowchart TD
    A[Frontend prediction form / customer ID] --> B[FastAPI prediction endpoint]
    B --> C{Prediction input}
    C -->|Raw feature payload| D[Validate required raw features]
    C -->|Customer ID for churn| E[Load CSV source data]
    E --> F[Build historical churn features]
    D --> G[Build one-row Pandas DataFrame]
    F --> G
    G --> H[Saved fitted preprocessor]
    H --> I[Saved XGBoost classifier]
    I --> J[Probability + configured threshold]
    J --> K[JSON prediction response]
    K --> A
```

### LangGraph workflow

```mermaid
flowchart TD
    S((START)) --> DA[Data Analyst Agent]
    DA --> CI[Customer Intelligence Agent]
    CI --> RF[Revenue Forecasting Agent]
    RF --> MI[Marketing Intelligence Agent]
    MI --> PP[Purchase Prediction Agent]
    PP --> CH[Churn Analysis Agent]
    CH --> E((END))
```

The graph is sequential. Purchase and churn nodes are skipped when no `customer_id` is supplied. Each executed node is wrapped by `execute_agent`, which records success/failure, duration, and a message through the activity tracker.

### Data flow

1. Backend services load CSV files from the project-root `data/` directory.
2. Services parse dates and coerce selected numeric/boolean fields.
3. Analytics services aggregate customer, transaction, session, and campaign data.
4. Prediction services construct a one-row DataFrame in the fitted raw-feature order, transform it using the saved preprocessor, and call XGBoost.
5. FastAPI returns JSON (or PDF bytes for the report endpoint).
6. The React frontend renders the response in dashboard pages and charts.

### Authentication flow

1. The frontend initializes the Supabase client from Vite environment variables.
2. A user requests an email or SMS OTP.
3. Supabase verifies the OTP.
4. Registration mode calls `submit_employee_registration(p_full_name)`.
5. The app fetches the authenticated user and looks up their row in `profiles`.
6. `AuthGate` allows entry only when the profile exists, `approval_status` is `approved`, and `role` is `admin` or `employee`.
7. Pending, rejected, missing, or invalid profiles are shown a status screen.

The backend API routes shown in this snapshot do not implement a Supabase JWT verification dependency. Do not assume that the frontend gate alone secures direct API access in a public deployment.

---

## 📊 Data and datasets

### Expected data files

The backend expects files in a top-level `data/` directory. **No `data/` directory or CSV files were present in the supplied ZIP**, so the actual row counts, column counts, value distributions, and exact dataset dtypes cannot be reported.

| Dataset | Purpose established by source code | Important columns referenced by code | Used by |
|---|---|---|---|
| `customers.csv` | Customer master/profile data. | `customer_id`, `age`, `country_code`, `region`, `signup_date`, `loyalty_score`, `email_open_rate`, `discount_usage_rate`, `avg_review_score`, `customer_tier`, `credit_limit` (and `referral_code` in Customer 360). | Dashboard, Customer 360, CLV, growth analytics, feature builder, segmentation, recommendations, simulation/report inputs. |
| `transactions.csv` | Order and revenue history. | `transaction_id`, `customer_id`, `transaction_timestamp`, `order_value`, `items_count`, `discount_applied`, `high_value_flag`; Customer 360 also reads `payment_method` and `shipping_speed`. | Dashboard, Customer 360, CLV, revenue forecast, growth analytics, purchase/churn feature building. |
| `sessions.csv` | Customer browsing/session behavior. | `session_id`, `customer_id`, `session_timestamp`, `session_duration`, `pages_viewed`, `cart_additions`, `bounce_flag`; feature builder additionally references `geo_ip_region` and `campaign_id`. | Growth analytics and purchase/churn feature building. |
| `geo_data.csv` | Geographic context joined to session regions. | `geo_ip_region`, `average_income`, `urban_ratio`, `internet_penetration`. | Purchase/churn feature builder. |
| `marketing_campaigns.csv` | Campaign metadata and budget/performance inputs. | `campaign_id`, `campaign_type`, `campaign_budget` are explicitly referenced; additional columns are consumed by marketing service and should be confirmed against the real file. | Marketing analytics, growth analytics, feature builder, workflow. |
| `train.csv` | Training-label data used for a dashboard historical purchase-rate KPI. | `target`. | Dashboard summary. |
| `test.csv` | Test customer IDs used as a feature in historical churn feature construction. | `customer_id`. | Churn feature builder. |
| `sample_submission.csv` | Expected competition/submission companion file, but no read/use was found in the inspected application paths. | Not verified. | Not verified as used by the application. |

### Dataset statistics

| Dataset | Records | Columns | Verification |
|---|---:|---:|---|
| `customers.csv` | Not available | Not available | File not included in archive |
| `transactions.csv` | Not available | Not available | File not included in archive |
| `sessions.csv` | Not available | Not available | File not included in archive |
| `geo_data.csv` | Not available | Not available | File not included in archive |
| `marketing_campaigns.csv` | Not available | Not available | File not included in archive |
| `train.csv` | Not available | Not available | File not included in archive |
| `test.csv` | Not available | Not available | File not included in archive |
| `sample_submission.csv` | Not available | Not available | File not included in archive |

### Data cleaning and feature engineering observed in code

- Dates are parsed with `pandas.to_datetime(..., errors="coerce")`.
- Numeric values are coerced with `pandas.to_numeric(..., errors="coerce")`.
- Monetary strings are cleaned by removing currency symbols, commas, and whitespace before numeric conversion.
- Boolean-like strings are normalized from values such as `TRUE/FALSE`, `Yes/No`, and `1/0`.
- In growth analytics, missing email-open rate is filled with its median; missing session duration and page views are filled with their respective medians; missing cart additions and bounce flags are filled with zero.
- Rows with missing `customer_id` or `order_value` are removed from the cleaned growth transaction table.
- Transaction and session data are aggregated at customer level and merged with customer profiles.
- The model preprocessing steps are loaded from fitted Joblib artifacts. The source inference code does not refit those transformers at prediction time.
- The feature builder creates tenure, session, transaction, cart, discount, high-value, geography, campaign, recency, and date-part features.
- The churn feature builder limits historical sessions and transactions to the configured snapshot date (`2024-06-28`) to build historical model inputs.

### Train/test split

The supplied runtime repository snapshot does not include the training notebooks or training scripts that establish the complete split strategy for both models. Churn metadata reports 181,982 training rows and five-fold validation metrics; purchase metadata reports 160,000 training rows and an OOF-derived classification threshold. Do not infer a split ratio or claim that a particular split method was used unless the training pipeline is supplied.

---

## 🤖 Machine learning models

### 1. Purchase prediction

**Task:** Binary classification using a saved XGBoost classifier.

| Item | Verified information |
|---|---|
| Model | XGBoost (`XGBClassifier`) |
| Training rows in metadata | 160,000 |
| Raw feature count | The service derives the required feature names from `preprocessor.feature_names_in_`; the metadata file does not state the raw count. |
| Processed feature count | 155 |
| Classification threshold | `0.17178063094615936` |
| Threshold source | `OOF_predictions` |
| Model parameters in metadata | 300 estimators, max depth 5, learning rate 0.05, min child weight 5, subsample 0.8, column sample by tree 0.8, random state 42, histogram tree method. |
| Target name/definition | Not documented in the included purchase metadata. |

**Inference process**

1. The service loads `purchase_prediction_preprocessor.joblib`, `purchase_prediction_xgboost.json`, and `purchase_prediction_metadata.json`.
2. The request must include a `customer_features` object containing every raw feature in the preprocessor's `feature_names_in_`.
3. The service orders the values into a one-row DataFrame.
4. The fitted preprocessor transforms the row.
5. XGBoost calculates class probabilities.
6. The positive-class probability is compared with the metadata threshold.
7. The API returns probability, binary prediction, threshold, model name, and raw/processed feature counts.

The `/purchase/defaults` route extracts training-derived imputer statistics from the fitted preprocessor and returns defaults for the expected raw features. This is a convenience for the frontend form; it is not a substitute for customer-specific source features.

**API routes:** `GET /api/v1/purchase/health`, `GET /api/v1/purchase/defaults`, `POST /api/v1/purchase/predict`.

**Artifacts:** `purchase_prediction_preprocessor.joblib`, `purchase_prediction_xgboost.json`, `purchase_prediction_metadata.json`.

### 2. Churn prediction (inactivity proxy)

**Task:** Binary classification of a derived 90-day inactivity proxy.

| Item | Verified information |
|---|---|
| Model | XGBoost |
| Target | `churn_proxy_90d` |
| Target definition in metadata | `1 = no session and no transaction during the 90-day future window`; `0 = at least one session or transaction` |
| Snapshot date | 2024-06-28 |
| Observation end | 2024-09-26 |
| Training rows | 181,982 |
| Raw features | 67 |
| Numeric / categorical features | 63 numeric / 4 categorical |
| Processed features | 181 |
| Threshold | 0.6 |
| Model parameters | 300 estimators, max depth 6, learning rate 0.05, subsample 0.8, column sample by tree 0.8 |
| Validation metadata | Best validation F1 0.9988997969 at threshold 0.6; five-fold mean ROC-AUC 0.9999162 (std 0.0000748); mean PR-AUC 0.9994022 (std 0.0006952). |

> **Target caveat:** The artifact metadata explicitly warns that this is a derived inactivity proxy, not documented ground-truth churn. The very high stored validation scores should be interpreted in light of that proxy-label construction and independently audited for leakage and temporal validity before business use. They are metadata values, not independently reproduced results in this repository snapshot.

**Feature construction**

`feature_builder.py` builds customer-level features from customers, sessions, transactions, geo data, campaigns, and test customer IDs. The historical churn path filters sessions and transactions to dates on or before 2024-06-28 and constructs activity, tenure, recency, transaction, session, geography, campaign, and calendar features.

**Inference process**

1. The customer-specific endpoint loads source data and builds the 67 raw features for the customer.
2. The service checks required raw feature names.
3. A one-row DataFrame is transformed using the saved preprocessor.
4. XGBoost calculates the positive-class probability.
5. The service compares that probability with threshold 0.6.
6. The response includes probability, risk flag, threshold, model, feature counts, target name/caveat, and snapshot date.

**API routes:** `GET /api/v1/churn/health`, `POST /api/v1/churn/predict`, `POST /api/v1/churn/customers/{customer_id}/predict`.

### 3. Revenue forecasting

**Objective:** Produce a six-month monthly revenue baseline.

- Source: `transactions.csv`, using `transaction_timestamp` and `order_value`.
- Training cutoff: 2024-08-31.
- Forecast period: September 2024 through February 2025.
- Method: **Seasonal-Naive**.
- Methodology: each forecast month takes the actual revenue from the same calendar month one year earlier.
- Output: up to 12 trailing historical monthly values and six forecast rows, each including month, forecast revenue, and method.
- Currency field in response: USD.

This is a deliberately simple benchmark. It does not update its training cutoff based on today's date and should not be presented as a current forward-looking forecast.

### 4. Customer Lifetime Value

The current CLV endpoint computes **historical CLV**, not predictive CLV:

```text
historical_clv = total_spent
```

`total_spent` is the sum of transaction `order_value` grouped by customer. The service also calculates order count, average order value, first/last purchase date, active/non-purchasing customer counts, repeat/one-time customer counts, and overall/purchaser average historical CLV.

No probabilistic customer lifetime, margin, discounting, or future revenue model is implemented in the inspected CLV route.

---

## 🧠 Agentic AI and workflows

### LangGraph workflow

The backend defines a `GrowthMindState` TypedDict and builds a compiled LangGraph `StateGraph`. Its six nodes execute in this fixed sequence:

1. **Data Analyst Agent** — calls `get_dashboard_summary()`.
2. **Customer Intelligence Agent** — takes KPI data from the dashboard summary and records it as customer insights.
3. **Revenue Forecasting Agent** — calls `get_revenue_forecast()`.
4. **Marketing Intelligence Agent** — calls `get_marketing_analytics()`.
5. **Purchase Prediction Agent** — if a customer ID is provided, builds purchase features and invokes the purchase model; otherwise marks the step skipped.
6. **Churn Analysis Agent** — if a customer ID is provided, builds churn features and invokes the churn model; otherwise marks the step skipped.

The workflow is exposed through `POST /api/v1/agents/run`. Its response includes workflow status, customer ID, timestamp, duration, completed agent names, and the outputs from each workflow node.

### Agent activity tracking

`activity_tracker.py` writes JSON Lines events to:

```text
artifacts/activity_events.jsonl
```

The FastAPI middleware records non-health `/api/v1/` request activity (excluding the agent activity endpoint and OPTIONS requests). Workflow nodes record agent name, operation, status, duration, and message. `GET /api/v1/agents/activity` returns a recent event summary and the configured workflow-agent list.

The event store is a local file, not a centralized event database. In ephemeral or horizontally scaled hosting, events may be lost or split across instances unless persistent shared storage is added.

### AI Growth Chat

The chat service:

- Sends a system instruction and the user's message to Ollama.
- Includes at most the last 10 valid user/assistant history entries.
- Truncates history content and the current message to 2,000 characters.
- Uses model name `qwen3:4b`, temperature `0.3`, `num_predict: 300`, and non-streaming output.
- Removes Qwen `<think>` blocks before returning the answer.
- Uses a fixed local URL: `http://localhost:11434/api/chat`.

The chat route is a local LLM integration. The inspected implementation does not show the chat model calling business APIs or tools to retrieve live project metrics; its system prompt describes the domain, but that alone does not make the chat grounded in current dashboard data.

---

## 📁 Repository structure

The following tree reflects the supplied ZIP archive. Generated caches, virtual environments, `node_modules`, and the absent `data/` folder are not shown.

```text
GrowthMind-AI/
├── .gitignore
├── README.md
├── artifacts/
│   └── models/
│       ├── churn_proxy_metadata.json
│       ├── churn_proxy_preprocessor.joblib
│       ├── churn_proxy_xgboost.json
│       ├── purchase_prediction_metadata.json
│       ├── purchase_prediction_preprocessor.joblib
│       └── purchase_prediction_xgboost.json
├── backend/
│   ├── requirements.txt
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── v1/
│   │   │       ├── __init__.py
│   │   │       ├── agent_activity.py
│   │   │       ├── chat.py
│   │   │       ├── churn.py
│   │   │       ├── clv.py
│   │   │       ├── customers.py
│   │   │       ├── growth.py
│   │   │       ├── marketing.py
│   │   │       ├── purchase.py
│   │   │       ├── revenue.py
│   │   │       ├── sales.py
│   │   │       └── workflow.py
│   │   ├── schemas/
│   │   │   └── __init__.py
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── activity_tracker.py
│   │       ├── chat_service.py
│   │       ├── churn_service.py
│   │       ├── customer_segmentation_service.py
│   │       ├── dashboard_service.py
│   │       ├── feature_builder.py
│   │       ├── growth_analytics_service.py
│   │       ├── growth_feedback_service.py
│   │       ├── growth_recommendation_service.py
│   │       ├── growth_report_service.py
│   │       ├── growth_simulator_service.py
│   │       ├── marketing_service.py
│   │       ├── purchase_service.py
│   │       ├── revenue_service.py
│   │       └── workflow_service.py
│   ├── audit_customer_coverage.py
│   ├── audit_purchase_feature_mapping.py
│   ├── audit_purchase_feature_tables.py
│   ├── audit_remaining_feature_candidates.py
│   ├── audit_source_data.py
│   ├── check_db.py
│   ├── create_database.py
│   ├── diagnose_page_features.py
│   ├── discover_feature_tables.py
│   ├── discover_remaining_feature_sources.py
│   ├── inspect_derived_formula_candidates.py
│   ├── inspect_models.py
│   ├── inspect_purchase_feature_coverage.py
│   ├── inspect_purchase_features.py
│   ├── inspect_purchase_sources.py
│   ├── patch_workflow.py
│   ├── search_training_features.py
│   ├── test_model_loading.py
│   ├── validate_existing_aggregates.py
│   ├── validate_page_imputation.py
│   └── verify_feature_aliases.py
└── frontend/
    ├── .gitignore
    ├── README.md
    ├── eslint.config.js
    ├── index.html
    ├── package.json
    ├── package-lock.json
    ├── vite.config.ts
    ├── tsconfig.json
    ├── tsconfig.app.json
    ├── tsconfig.node.json
    ├── public/
    │   ├── favicon.svg
    │   └── icons.svg
    └── src/
        ├── App.css
        ├── App.tsx
        ├── ConnectedAnalyticsPages.tsx
        ├── index.css
        ├── main.tsx
        ├── assets/
        │   ├── hero.png
        │   ├── react.svg
        │   └── vite.svg
        ├── auth/
        │   ├── AuthContext.tsx
        │   ├── AuthGate.tsx
        │   └── AuthScreen.tsx
        └── lib/
            └── supabase.ts
```

### Important folders

- `backend/app/api/v1/` — FastAPI routers and request models.
- `backend/app/services/` — data access, analytics, ML inference, chat, reporting, and workflow logic.
- `backend/app/schemas/` — reserved schema package; no populated schema files in this snapshot.
- `artifacts/models/` — serialized preprocessing pipelines, XGBoost model files, and metadata.
- `frontend/src/auth/` — Supabase session/profile state, authentication screen, and access gate.
- `frontend/src/lib/` — Supabase client initialization.
- `backend/` root scripts — audit, feature inspection, database helper, model inspection, and validation utilities. They are development/diagnostic scripts, not all part of the web-server startup path.

---

## ⚙️ Installation and local setup

### Prerequisites

- Windows 10/11 with PowerShell.
- Python version compatible with the pinned backend packages. **Python 3.11 is a reasonable starting point; the source snapshot does not declare a tested Python version.**
- Node.js and npm compatible with Vite 8 (use a current Node.js LTS release).
- Git.
- The original project datasets placed in `data/` (not included in the supplied ZIP).
- A configured Supabase project for authentication.
- Ollama installed locally and the `qwen3:4b` model pulled if using AI Growth Chat.

### 1. Clone the repository

```powershell
git clone https://github.com/vistech703/GrowthMind_AI.git
cd GrowthMind_AI
```

### 2. Create and activate a Python virtual environment

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation for the current user, review your local execution-policy settings before proceeding. Do not disable security controls globally just to run the project.

### 3. Install backend dependencies

```powershell
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
```

### 4. Restore the required data directory

Create the directory if it is not present:

```powershell
New-Item -ItemType Directory -Force data
```

Place the project CSV files in the repository-root `data\` directory, using the filenames and columns described in [Data and datasets](#-data-and-datasets). The archive supplied for this README does not contain these files. The backend will raise `FileNotFoundError` for routes whose required CSVs are missing.

### 5. Configure Supabase frontend variables

Create `frontend\.env.local`:

```powershell
@'
VITE_SUPABASE_URL=https://YOUR_PROJECT_ID.supabase.co
VITE_SUPABASE_PUBLISHABLE_KEY=YOUR_SUPABASE_PUBLISHABLE_KEY
'@ | Set-Content frontend\.env.local
```

Replace the placeholders with values from your Supabase project. The Supabase `profiles` table and `submit_employee_registration` RPC must also exist and match the fields/arguments used by the frontend. Their SQL definitions are not included in this repository snapshot.

### 6. Install frontend dependencies

```powershell
cd frontend
npm ci
```

### 7. Start the backend

Open a PowerShell terminal at the repository root:

```powershell
.\.venv\Scripts\Activate.ps1
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The API root is `http://127.0.0.1:8000`. FastAPI's interactive documentation is available at `http://127.0.0.1:8000/docs` when the server starts successfully.

### 8. Start the frontend

Open a second PowerShell terminal:

```powershell
cd GrowthMind_AI\frontend
npm run dev
```

Vite normally serves the app at `http://localhost:5173`. The backend CORS allowlist in the supplied code includes `http://localhost:5173` and `http://127.0.0.1:5173`.

### 9. Optional: enable AI Growth Chat

In another terminal:

```powershell
ollama pull qwen3:4b
ollama serve
```

The chat service is hard-coded to `http://localhost:11434/api/chat`. Keep Ollama running on the same machine as the backend for the current implementation.

### 10. Open the application

Visit:

```text
http://localhost:5173
```

The source code does not include the data files or Supabase project configuration, so a successful end-to-end launch depends on supplying those external prerequisites.

---

## 🔐 Environment variables and configuration

### Frontend variables

| Variable | Required | Purpose | Example |
|---|---|---|---|
| `VITE_SUPABASE_URL` | Yes | Supabase project URL used by `createClient`. | `https://YOUR_PROJECT_ID.supabase.co` |
| `VITE_SUPABASE_PUBLISHABLE_KEY` | Yes | Supabase publishable/anon client key used by the browser client. | `YOUR_SUPABASE_PUBLISHABLE_KEY` |

Vite exposes `VITE_` variables to browser-side code. Only use a Supabase publishable/anon key here; never put a Supabase service-role key or other privileged secret in a `VITE_` variable.

### Backend configuration observed

| Setting | Current source behavior |
|---|---|
| API host/port | Not read from an environment variable in the inspected app; local command uses Uvicorn on `127.0.0.1:8000`. |
| CORS | Hard-coded to `http://localhost:5173` and `http://127.0.0.1:5173`. |
| Dataset directory | Project-root `data/`. |
| Model directory | Project-root `artifacts/models/`. |
| Ollama URL | Hard-coded to `http://localhost:11434/api/chat`. |
| Ollama model | Hard-coded to `qwen3:4b`. |

No backend `.env` variable references were found in the inspected application source. For a production deployment, make the API URL, CORS origins, data paths, and Ollama endpoint configurable rather than editing source constants.

---

## 🔌 API reference

Base URL:

```text
http://127.0.0.1:8000/api/v1
```

All endpoints below are registered in `backend/app/main.py` or the included v1 routers. Request/response details are summarized from route definitions and service return structures. Data-dependent responses require the external CSV files.

### Health and dashboard

| Method | Endpoint | Purpose | Parameters / body | Response |
|---|---|---|---|---|
| `GET` | `/` | Backend root status. | None | Project name, status, message. |
| `GET` | `/health` | API health check. | None | Status, service, version. |
| `GET` | `/dashboard/summary` | Dashboard KPIs and chart data. | Query: `refresh` boolean, default `false`. | KPI object, customer tiers, monthly revenue, modules, timestamp. |

### Purchase prediction

| Method | Endpoint | Purpose | Parameters / body | Response |
|---|---|---|---|---|
| `GET` | `/purchase/health` | Purchase model readiness metadata. | None | Model name and raw/processed feature counts. |
| `GET` | `/purchase/defaults` | Gets imputer-derived defaults for raw model inputs. | None | `defaults` object keyed by raw feature name. |
| `POST` | `/purchase/predict` | Predicts purchase probability. | JSON: `{"customer_features": {"FEATURE_NAME": "VALUE"}}`; all required raw features must be supplied. | `result` with probability, binary prediction, threshold, model, and feature counts. |

### Churn prediction

| Method | Endpoint | Purpose | Parameters / body | Response |
|---|---|---|---|---|
| `GET` | `/churn/health` | Churn model readiness metadata. | None | Raw and processed feature counts. |
| `POST` | `/churn/predict` | Scores a supplied feature record. | JSON: `{"customer_features": {"FEATURE_NAME": "VALUE"}}`; all required raw features must be supplied. | `result` with probability, risk flag, threshold, target and caveat. |
| `POST` | `/churn/customers/{customer_id}/predict` | Builds historical features and scores a customer ID. | Path: integer `customer_id`. | Customer ID and churn result. |

### Customers and CLV

| Method | Endpoint | Purpose | Parameters / body | Response |
|---|---|---|---|---|
| `GET` | `/customers/list` | Lists customer IDs with optional text filtering. | Query: `limit` (default 100, max 5000), `offset` (default 0), `search` (default empty). | Total/filtered counts, pagination, customer IDs. |
| `GET` | `/customers/{customer_id}` | Customer 360 profile and purchase history. | Path: integer `customer_id`. | Customer profile, purchase summary, up to 10 recent transactions. |
| `GET` | `/clv/analytics` | Historical CLV summary and customer records. | Query: `limit` 1–500 (default 50), `offset` >= 0, `search`. | Summary metrics and paginated customer records. |

### Sales, marketing, and revenue

| Method | Endpoint | Purpose | Parameters / body | Response |
|---|---|---|---|---|
| `GET` | `/sales/analytics` | Sales KPIs, monthly revenue, and customer tiers. | None | Status, timestamp, KPIs, monthly revenue, tiers. |
| `GET` | `/marketing/analytics` | Campaign analytics. | None | Object returned by `get_marketing_analytics()`. |
| `GET` | `/revenue/health` | Revenue service readiness/method. | None | Seasonal-naive method and six-month horizon. |
| `GET` | `/revenue/forecast` | Historical monthly revenue and six forecast rows. | None | Training cutoff, historical months, forecast, caveat. |

### Growth analytics and reports

| Method | Endpoint | Purpose | Parameters / body | Response |
|---|---|---|---|---|
| `GET` | `/growth/segments` | Customer segment summary. | None | Reference date, customer count, segment count, segment rows. |
| `POST` | `/growth/segments/refresh` | Clears caches/reloads growth data and segments. | None | Refresh status and customer count. |
| `GET` | `/growth/recommendations` | Returns generated business recommendations. | None | Recommendation service result. |
| `POST` | `/growth/recommendations/refresh` | Refreshes data and recommendation/segment caches. | None | Refresh status and recommendation/customer counts. |
| `POST` | `/growth/simulate` | Runs a growth scenario. | JSON fields below. | Baseline and estimated scenario/projection output. |
| `GET` | `/growth/customer-experience` | Customer experience analysis. | None | Result from customer-experience service. |
| `GET` | `/growth/report` | Generates a PDF report. | None | `application/pdf` attachment named `GrowthMind_Business_Report.pdf`. |

Simulation request model:

```json
{
  "customer_growth_pct": 10,
  "retention_improvement_pct": 5,
  "aov_increase_pct": 10
}
```

Each field defaults to the shown value and is validated between `-100` and `500`.

### Agents and chat

| Method | Endpoint | Purpose | Parameters / body | Response |
|---|---|---|---|---|
| `POST` | `/agents/run` | Invokes the sequential LangGraph workflow. | JSON: `{"customer_id": 123}`; `customer_id` may be omitted or null. | Workflow status, completed agents, node outputs, duration. |
| `GET` | `/agents/activity` | Returns recent API/agent activity. | None | Agent summaries, workflow events, event count, event-store path. |
| `GET` | `/chat/health` | Reports configured chat provider/model. | None | Chat service status, Ollama provider, `qwen3:4b`. |
| `POST` | `/chat/` | Sends a message to local Ollama. | JSON: `{"message":"...", "history":[]}`; message length 1–4000. | Status, answer message, model. |

### Example PowerShell requests

Health check:

```powershell
Invoke-RestMethod -Method Get `
  -Uri "http://127.0.0.1:8000/api/v1/health"
```

Dashboard summary:

```powershell
Invoke-RestMethod -Method Get `
  -Uri "http://127.0.0.1:8000/api/v1/dashboard/summary"
```

Purchase defaults:

```powershell
Invoke-RestMethod -Method Get `
  -Uri "http://127.0.0.1:8000/api/v1/purchase/defaults"
```

Customer list:

```powershell
Invoke-RestMethod -Method Get `
  -Uri "http://127.0.0.1:8000/api/v1/customers/list?limit=20&offset=0"
```

Run the workflow without a customer-specific prediction step:

```powershell
$body = @{} | ConvertTo-Json
Invoke-RestMethod -Method Post `
  -Uri "http://127.0.0.1:8000/api/v1/agents/run" `
  -ContentType "application/json" `
  -Body $body
```

Chat request (requires local Ollama):

```powershell
$body = @{
  message = "Summarize the purpose of the GrowthMind AI platform."
  history = @()
} | ConvertTo-Json -Depth 5

Invoke-RestMethod -Method Post `
  -Uri "http://127.0.0.1:8000/api/v1/chat/" `
  -ContentType "application/json" `
  -Body $body
```

A verified sample prediction response is not included because actual model execution and customer data were not run as part of this repository inspection. Use `/docs` to inspect the generated OpenAPI schema for the running instance.

---

## 🧩 Saved model artifacts

All six model files are present in `artifacts/models/`.

| File | Purpose |
|---|---|
| `purchase_prediction_preprocessor.joblib` | Fitted preprocessing object for purchase model raw features. Loaded with `joblib.load()`. |
| `purchase_prediction_xgboost.json` | Saved XGBoost purchase classifier. Loaded with `XGBClassifier.load_model()`. |
| `purchase_prediction_metadata.json` | Purchase model settings, training row count, processed feature count, classification threshold, threshold source, and prediction output filename. |
| `churn_proxy_preprocessor.joblib` | Fitted preprocessing object for churn-proxy raw features. Loaded with `joblib.load()`. |
| `churn_proxy_xgboost.json` | Saved XGBoost churn-proxy classifier. Loaded with `XGBClassifier.load_model()`. |
| `churn_proxy_metadata.json` | Churn proxy target definition, snapshot/observation dates, model settings, feature counts, threshold, and validation metadata. |

### Model loading behavior

Both prediction services resolve artifact paths relative to the repository root and validate that required files exist during service initialization. They load the fitted preprocessor, load the XGBoost model, and read the corresponding JSON metadata. The churn service also compares the model's processed feature count with the metadata value. The purchase service checks that the model has 155 processed features.

> **Compatibility:** Joblib artifacts are Python-object serialization files. Load them only from a trusted source and use compatible dependency versions. The supplied requirements pin XGBoost and scikit-learn versions, but compatibility should still be checked in the target environment.

---

## 🖼️ Screenshots and demo

Screenshots were not included in the supplied source archive. Add actual screenshots to a repository folder such as `docs/screenshots/` and replace the placeholders below with committed relative image paths.

| Screen | Screenshot |
|---|---|
| Login / OTP page | `<!-- Add: docs/screenshots/login.png -->` |
| Executive Dashboard | `<!-- Add: docs/screenshots/dashboard.png -->` |
| Customer Analytics / Customer 360 | `<!-- Add: docs/screenshots/customer-360.png -->` |
| Purchase Prediction | `<!-- Add: docs/screenshots/purchase-prediction.png -->` |
| Churn Prediction | `<!-- Add: docs/screenshots/churn-prediction.png -->` |
| Revenue Forecasting | `<!-- Add: docs/screenshots/revenue-forecast.png -->` |
| Marketing Analytics | `<!-- Add: docs/screenshots/marketing-analytics.png -->` |
| AI Growth Chat | `<!-- Add: docs/screenshots/ai-growth-chat.png -->` |
| Agent Activity | `<!-- Add: docs/screenshots/agent-activity.png -->` |

Example after adding a real screenshot:

```markdown
![GrowthMind AI Executive Dashboard](docs/screenshots/dashboard.png)
```

No live demo URL or deployed application was verified in the supplied files.

---

## ☁️ Deployment considerations

The source snapshot is configured primarily for local development. A production deployment requires several changes and external resources.

### Frontend: Vercel or Render Static Site

Typical build settings:

| Setting | Value |
|---|---|
| Root directory | `frontend` |
| Install command | `npm ci` |
| Build command | `npm run build` |
| Output directory | `dist` |

Set `VITE_SUPABASE_URL` and `VITE_SUPABASE_PUBLISHABLE_KEY` in the hosting provider's build environment.

**Required code/configuration change:** The current frontend hard-codes `http://127.0.0.1:8000/api/v1` in `App.tsx` and `ConnectedAnalyticsPages.tsx`. A deployed browser cannot use that address to reach a developer's machine. Introduce a configurable variable such as `VITE_API_BASE_URL` and use it in both files before deploying.

### Backend: Render or another Python host

A possible Render configuration, subject to provider/runtime compatibility:

| Setting | Value |
|---|---|
| Root directory | `backend` |
| Build/install command | `pip install -r requirements.txt` |
| Start command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |

The backend expects the repository-root `artifacts/` and `data/` directories. If the service root is set to `backend`, verify paths carefully: current service code resolves `PROJECT_ROOT` as the repository root from the source tree. Preserve that layout or revise paths deliberately.

### CORS

The current CORS list only allows local Vite origins. Add the exact production frontend origin(s) to the backend's CORS configuration. Do not use an unrestricted wildcard with credentialed requests.

### Data and model files

- Provide all required CSV files in a persistent, accessible location and update the data-loading implementation if they are not packaged with the backend.
- Ensure all six model artifacts are available at the relative paths expected by the prediction services.
- Large datasets should generally be stored in durable object storage or a managed data platform rather than relying on an ephemeral application filesystem.
- If using local files on a host, confirm persistent disk behavior and mount paths.

### Supabase

Configure the production Supabase URL and publishable key in the frontend hosting environment. Create and validate the `profiles` table, `submit_employee_registration` RPC, and appropriate Row Level Security policies. The supplied source archive does not include the SQL needed to reproduce these database objects.

The backend API routes shown here do not visibly validate Supabase access tokens. Add backend authentication/authorization before exposing sensitive customer data or prediction endpoints publicly; frontend route gating is not an API security boundary.

### Ollama in cloud hosting

The chat implementation calls `localhost:11434`. In a cloud container, `localhost` refers to that container, not the developer's laptop. A hosted backend will not automatically be able to reach a local Ollama instance. Use a separately hosted model service or a secured, configurable LLM endpoint and update the chat service accordingly.

### Free-tier and operational limits

Free hosting tiers may sleep, limit CPU/RAM, restrict persistent disks, or be unsuitable for loading large Pandas datasets and ML artifacts. XGBoost inference, data aggregation, report generation, and local LLM inference can require substantial memory/CPU. Validate cold starts, memory, request timeouts, disk persistence, and model-loading time before selecting a hosting tier.

> **Deployment status:** No successful Vercel, Render, or Supabase production deployment is established by the supplied source files.

---

## 🧪 Testing and validation

### Existing validation utilities

The backend archive includes scripts for model loading, feature inspection, data audits, feature mapping, alias checks, imputation validation, and aggregate validation. These are useful project diagnostics, but their presence does not prove that all checks pass in a fresh environment.

Notable scripts include:

- `backend/test_model_loading.py`
- `backend/inspect_models.py`
- `backend/audit_source_data.py`
- `backend/audit_customer_coverage.py`
- `backend/audit_purchase_feature_mapping.py`
- `backend/inspect_purchase_feature_coverage.py`
- `backend/validate_existing_aggregates.py`
- `backend/validate_page_imputation.py`
- `backend/verify_feature_aliases.py`

Run a model-loading check from the backend directory after installing dependencies and ensuring the artifact paths are intact:

```powershell
cd backend
python test_model_loading.py
```

### API health checks

With the backend running:

```powershell
Invoke-RestMethod "http://127.0.0.1:8000/api/v1/health"
Invoke-RestMethod "http://127.0.0.1:8000/api/v1/purchase/health"
Invoke-RestMethod "http://127.0.0.1:8000/api/v1/churn/health"
Invoke-RestMethod "http://127.0.0.1:8000/api/v1/revenue/health"
Invoke-RestMethod "http://127.0.0.1:8000/api/v1/chat/health"
```

Health endpoints that initialize model services still require the corresponding model artifacts and compatible dependencies.

### Frontend checks

```powershell
cd frontend
npm ci
npm run lint
npm run build
```

`npm run build` runs the TypeScript project build followed by Vite's production build.

### Recommended validation before release

- Confirm all expected CSV files exist and required columns are present.
- Validate customer IDs and join-key coverage across datasets.
- Re-run the model artifact loading checks in the deployment environment.
- Test prediction inputs with known, non-sensitive examples.
- Audit churn-proxy label construction, temporal leakage, and the unusually high validation scores before using the model for operational decisions.
- Confirm the frontend API base URL and backend CORS origins match the deployment.
- Verify Supabase OTP, profile lookup, approval gating, RPC behavior, and RLS policies.
- Test report downloads and event-file persistence.
- Test Ollama connectivity separately from the API health endpoint; chat health reports configured provider/model metadata and does not prove the model is reachable.

---

## 🔒 Security notes

- Keep `.env` and `.env.local` files out of version control. Never commit service-role keys, passwords, tokens, or private credentials.
- Only use the Supabase publishable key in browser code. Protect privileged Supabase keys on trusted server infrastructure only.
- Enforce authorization on the backend, not only in React route/UI logic.
- Add Supabase JWT verification or another authenticated API security mechanism before exposing customer endpoints publicly.
- Configure Supabase RLS policies for the `profiles` table and any user-related data.
- Restrict CORS to known frontend origins.
- Validate request sizes, types, customer identifiers, and feature payloads.
- Treat customer CSVs and model inputs as sensitive business data; avoid logging raw records or personally identifiable information.
- Load Joblib files only from trusted sources.
- Use persistent, access-controlled storage for datasets and activity logs.
- Review `.gitignore` before committing. The source archive contains root and frontend `.gitignore` files, but a local check is still needed to ensure no secrets or private datasets are staged.

---

## ⚠️ Limitations and future roadmap

### Current limitations visible in the source snapshot

1. **Dataset files are external to the supplied archive.** The backend depends on CSVs in the root `data/` folder; a clean clone of this archive will not have the data needed for analytics routes.
2. **Local API URL is hard-coded in the frontend.** Production frontend configuration is required.
3. **CORS is local-only.** Production origins must be configured explicitly.
4. **Ollama is local-only.** Chat uses a fixed localhost URL and `qwen3:4b`.
5. **Revenue forecast uses a fixed historical cutoff.** It produces September 2024–February 2025 values based on same-month-prior-year revenue, not a rolling current forecast.
6. **CLV is historical revenue.** It does not estimate future customer value or profit.
7. **Churn is a proxy target.** The model predicts a derived 90-day inactivity label, not a verified business churn label.
8. **Validation metrics require independent review.** The high churn validation scores in metadata should be audited for leakage and label construction effects.
9. **Activity tracking is file-based.** `artifacts/activity_events.jsonl` is local to the backend filesystem.
10. **Supabase database setup is not bundled.** Profile schema, registration RPC, and RLS policies must be provisioned separately.
11. **Backend route authentication is not visible.** The inspected API does not show JWT verification or role enforcement.
12. **No deployment configuration or live deployment evidence was included.**

### Future improvements

- Add a documented data-ingestion process, dataset versioning, schema validation, and reproducible preprocessing.
- Add automated model retraining and artifact versioning.
- Establish leakage-resistant temporal validation and report calibration, precision/recall, ROC-AUC, PR-AUC, and business-threshold trade-offs.
- Replace the inactivity proxy with a business-approved churn definition and label window.
- Develop a true forward-looking CLV model using margin, retention, and discounting assumptions.
- Compare seasonal-naive revenue forecasts with statistical and machine-learning baselines, and evaluate them with rolling backtests.
- Make backend URL, CORS, data paths, and LLM provider configurable through environment variables.
- Add backend authentication, authorization, rate limiting, and request auditing.
- Replace local JSONL activity storage with a durable centralized event store.
- Connect chat to explicitly permitted analytics tools if grounded, live business answers are required.
- Improve LangGraph orchestration with conditional routing, retries, typed node outputs, and stronger failure isolation.
- Add automated unit, integration, API-contract, and frontend tests to CI.
- Add structured logs, metrics, tracing, model monitoring, and drift detection.
- Deploy datasets and model artifacts through scalable, access-controlled storage.

---

## 👤 Author

| Field | Details |
|---|---|
| Developer | `Vishal Prajapati` |
| GitHub | `[https://github.com/YOUR_GITHUB_USERNAM](https://github.com/vistech703/GrowthMind_AI)` |
| LinkedIn | `(https://www.linkedin.com/in/vishal-prajapati-abb62931a?)` |
| Contact | `vp732111@gmail.com` |

---

## 📄 License

No license file was present in the supplied source archive. Add a `LICENSE` file and update this section before distributing the project for reuse.

---

*GrowthMind AI — an e-commerce growth intelligence project combining analytics, machine learning, workflow orchestration, and a local LLM interface.*
