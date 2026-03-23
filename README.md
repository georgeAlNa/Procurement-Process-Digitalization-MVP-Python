# ProcureFlow – Procurement Process Digitalization MVP

> **AVERROA IT Launchpad Syria Cohort – Assignment 2**
>
> A production-quality Flask MVP that digitalizes the manual procurement
> cycle of a manufacturing factory: from Purchase Request creation through
> manager approval to professional vendor-ready RFQ PDF generation.

---

## Table of Contents

1. [Project Description](#1-project-description)
2. [MVP Features](#2-mvp-features)
3. [Technology Rationale](#3-technology-rationale)
4. [Architecture Overview](#4-architecture-overview)
5. [Database Design](#5-database-design)
6. [Directory Structure](#6-directory-structure)
7. [Setup Instructions](#7-setup-instructions)
8. [Running the Application](#8-running-the-application)
9. [Workflow Walkthrough](#9-workflow-walkthrough)

---

## 1. Project Description

The factory's procurement cycle was entirely manual:

| Step | Pain Point |
|---|---|
| Planner creates PR on paper/Excel | No standard format, no audit trail |
| Buyer emails vendors for quotes | Manual copy-paste, no traceability |
| 3 offers collected and compared | No structured comparison, error-prone |
| Purchase Order created | Repetitive data entry from scratch |

**ProcureFlow** replaces the first two steps with a structured digital
workflow enforcing the correct approval sequence:

```
PR Created (Draft) → Manager Approval → RFQ Generated → PDF Sent to Vendor
```

---

## 2. MVP Features

| # | Feature | Detail |
|---|---|---|
| F1 | **Purchase Request Creation** | Auto-numbered PRs (PR-YYYYMM-XXXX), product & material selection from BOM master data |
| F2 | **Approval Workflow** | PRs start in `Draft`; a manager must approve before any RFQ can be generated |
| F3 | **Rejection Workflow** | Managers can reject a PR with a recorded reason |
| F4 | **RFQ Generation** | One RFQ per vendor, auto-numbered (RFQ-YYYYMM-XXXX), linked to source PR |
| F5 | **PDF Download** | Professional vendor-ready PDF generated in-memory via ReportLab, instantly downloadable |
| F6 | **Dashboard** | KPI cards showing pipeline metrics: total PRs, draft, approved, RFQs issued |
| F7 | **Master Data** | Products, Raw Materials, BOM entries, and Vendors pre-seeded |

---

## 3. Technology Rationale

| Layer | Choice | Why |
|---|---|---|
| **Framework** | Flask + Blueprints | Lightweight and modular — ideal for MVP scope without Django overhead |
| **ORM** | Flask-SQLAlchemy | Clean model/DB separation; DB-agnostic (SQLite → PostgreSQL via one env var) |
| **Migrations** | Flask-Migrate (Alembic) | Schema versioning from day one — production-ready from the start |
| **Forms** | Flask-WTF + WTForms | CSRF protection, server-side validation, DRY form definitions |
| **PDF** | ReportLab | Pure Python, no external binary dependencies (unlike WeasyPrint which requires GTK), full layout control |
| **UI** | Bootstrap 5 + Jinja2 | Zero JS framework overhead; responsive; professional appearance |
| **Config** | python-dotenv | 12-factor app pattern — secrets never in source code |
| **Database** | SQLite (dev) | Zero-config for local MVP; swap to PostgreSQL by changing `DATABASE_URL` |

---

## 4. Architecture Overview

```
Browser (Bootstrap 5 + Jinja2)
         │  HTTP
         ▼
┌─────────────────────────────────────────────────────┐
│                  Flask Application                  │
│                                                     │
│  ┌──────────┐  ┌──────────────────┐  ┌──────────┐  │
│  │ main BP  │  │purchase_requests │  │  rfq BP  │  │
│  │dashboard │  │  BP (CRUD+flow)  │  │  +PDF    │  │
│  └──────────┘  └────────┬─────────┘  └────┬─────┘  │
│                         │                 │         │
│  ┌──────────────────────▼─────────────────▼──────┐  │
│  │              Service Layer                    │  │
│  │  PurchaseRequestService │ RFQService          │  │
│  │  PDFService             │ NumberGeneratorSvc  │  │
│  └──────────────────────┬────────────────────────┘  │
│                         │                           │
│  ┌──────────────────────▼────────────────────────┐  │
│  │         SQLAlchemy ORM Models                 │  │
│  │  Product · RawMaterial · BOM                  │  │
│  │  Vendor  · PurchaseRequest · RFQ              │  │
│  └──────────────────────┬────────────────────────┘  │
└─────────────────────────┼───────────────────────────┘
                          │
               ┌──────────▼──────────┐
               │  SQLite / Postgres  │
               │  instance/          │
               └─────────────────────┘
```

**Design principles applied:**

- **Blueprints** — each domain (main, purchase\_requests, rfq) is fully isolated
- **Service layer** — all business logic lives in `service.py`; routes only handle HTTP concerns
- **SOLID** — Single Responsibility per class; Open/Closed via config injection; Dependency Inversion via service abstraction
- **OOP** — Models are rich objects with computed properties (`is_approved`, `can_generate_rfq`, `status_badge_class`)
- **DRY** — Number generation, PDF building, and form validation are each centralised in one place

---

## 5. Database Design

```
┌──────────────┐       ┌─────────────┐       ┌──────────────────┐
│   products   │──────<│     bom     │>──────│  raw_materials   │
│──────────────│       │─────────────│       │──────────────────│
│ id (PK)      │       │ id (PK)     │       │ id (PK)          │
│ code (UQ)    │       │ product_id  │       │ code (UQ)        │
│ name         │       │ material_id │       │ name             │
│ description  │       │ qty_per_unit│       │ unit_of_measure  │
└──────────────┘       │ uom         │       │ description      │
                       └─────────────┘       └──────────────────┘

┌──────────────────────────┐        ┌──────────────────────┐
│    purchase_requests     │──────<│         rfqs         │
│──────────────────────────│        │──────────────────────│
│ id (PK)                  │        │ id (PK)              │
│ pr_number (UQ)           │        │ rfq_number (UQ)      │
│ product_id (FK)          │        │ pr_id (FK)           │
│ material_id (FK)         │        │ vendor_id (FK)       │
│ quantity                 │        │ quotation_due_date   │
│ unit_of_measure          │        │ status               │
│ requested_date           │        │ notes                │
│ requester_name           │        │ created_at           │
│ notes                    │        └──────────────────────┘
│ status                   │
│ approved_by              │        ┌──────────────────────┐
│ approved_at              │        │       vendors        │
│ rejection_reason         │        │──────────────────────│
│ created_at / updated_at  │        │ id (PK)              │
└──────────────────────────┘        │ name                 │
                                    │ contact_name         │
                                    │ email / phone        │
                                    │ country / address    │
                                    └──────────────────────┘
```

**Status enums:**

- `PurchaseRequest.status` → `Draft` | `Approved` | `Rejected`
- `RFQ.status` → `Sent` | `Received` | `Closed`

**Key constraint:** `RFQ` can only be created when the parent
`PurchaseRequest.status == 'Approved'` — enforced at the service layer.

---

## 6. Directory Structure

```
procurement_mvp/
├── app/
│   ├── __init__.py                   # Application factory (create_app)
│   ├── config.py                     # Dev / Prod / Test config classes
│   ├── extensions.py                 # db, migrate, csrf instances
│   │
│   ├── models/
│   │   ├── __init__.py               # Re-exports all models
│   │   ├── product.py
│   │   ├── raw_material.py
│   │   ├── bom.py
│   │   ├── vendor.py
│   │   ├── purchase_request.py       # PRStatus enum + PurchaseRequest
│   │   └── rfq.py                    # RFQStatus enum + RFQ
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── number_generator.py       # Auto-numbering: PR-YYYYMM-XXXX
│   │   └── pdf_service.py            # ReportLab PDF builder
│   │
│   ├── blueprints/
│   │   ├── main/
│   │   │   ├── __init__.py
│   │   │   └── routes.py             # Dashboard KPIs
│   │   ├── purchase_requests/
│   │   │   ├── __init__.py
│   │   │   ├── routes.py             # List / Create / Detail / Approve / Reject
│   │   │   ├── forms.py              # PurchaseRequestForm, ApprovalForm, RejectionForm
│   │   │   └── service.py            # PurchaseRequestService
│   │   └── rfq/
│   │       ├── __init__.py
│   │       ├── routes.py             # List / Create / Detail / Download PDF
│   │       ├── forms.py              # RFQForm
│   │       └── service.py            # RFQService
│   │
│   ├── templates/
│   │   ├── base.html                 # Sidebar layout, topbar, flash messages
│   │   ├── main/
│   │   │   └── dashboard.html
│   │   ├── purchase_requests/
│   │   │   ├── list.html
│   │   │   ├── create.html
│   │   │   └── detail.html           # Inline approve/reject forms
│   │   └── rfq/
│   │       ├── list.html
│   │       ├── create.html
│   │       └── detail.html           # PDF download + mailto link
│   │
│   └── static/
│       └── css/
│           └── custom.css            # Full design system (tokens, KPIs, tables)
│
├── seed_data.py                      # Populates products, materials, BOM, vendors
├── run.py                            # Entry point
├── requirements.txt
├── .env.example
└── README.md
```

---

## 7. Setup Instructions

### Prerequisites

- Python 3.10 or higher
- `pip`

### Step 1 — Clone or copy the project

```bash
cd ~/projects
# copy the procurement_mvp folder here
cd procurement_mvp
```

### Step 2 — Create and activate a virtual environment

```bash
# Create
python -m venv venv

# Activate (Linux / macOS)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Configure environment variables

```bash
cp .env.example .env
```

Open `.env` and set at minimum:

```dotenv
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=replace-with-a-long-random-string

# Optional: customise company branding shown on PDFs
COMPANY_NAME=FactoryCo
COMPANY_ADDRESS=123 Industrial Zone, Damascus, Syria
COMPANY_EMAIL=procurement@factoryco.com
COMPANY_PHONE=+963-11-000-0000
```

> **Tip:** Generate a strong secret key with:
> `python -c "import secrets; print(secrets.token_hex(32))"`

### Step 5 — Initialise the database

```bash
# Create all tables
flask db init
flask db migrate -m "initial schema"
flask db upgrade
```

Or use the shortcut (no migration history):

```bash
python -c "from app import create_app; from app.extensions import db; app = create_app(); app.app_context().push(); db.create_all()"
```

### Step 6 — Seed master data

```bash
python seed_data.py
```

This populates:

- 3 Products (Product A – Valve, Product B – Frame, Product C – Chemical Unit)
- 6 Raw Materials (Carbon Steel Sheet, SS Rod, Resin, Copper Wire, Rubber Gasket, Bolt Sets)
- 9 BOM entries linking products to their materials
- 4 Vendors (Germany, UAE, Turkey, China)

---

## 8. Running the Application

```bash
python run.py
```

Then open your browser at: **http://localhost:5000**

Or via the Flask CLI:

```bash
flask run
```

---

## 9. Workflow Walkthrough

Follow these steps to go from zero to a downloaded RFQ PDF:

**Step 1 — Create a Purchase Request**

Navigate to **Purchase Requests → New PR**.
Fill in the product, material, quantity, required date, and your name.
Submit → PR is created in `Draft` status with number `PR-202603-XXXX`.

**Step 2 — Approve the PR**

Open the PR detail page. In the right panel, enter the approving
manager's name and click **Approve PR**.
Status changes to `Approved`.

> ⚠️ If you try to generate an RFQ from a `Draft` PR, the system will
> block it with a clear error message.

**Step 3 — Generate an RFQ**

From the approved PR detail page, click **Generate RFQ**.
Select a vendor and set the quotation due date. Submit.
RFQ is created with number `RFQ-202603-XXXX`.

**Step 4 — Download the PDF**

On the RFQ detail page, click **Download PDF**.
A professionally formatted PDF is generated in-memory and downloaded.
Attach it to an email to the vendor — the page even provides a
pre-filled **Compose Email** link.

---

## Acknowledgements

Built as Assignment 2 for the **AVERROA IT Launchpad Syria Cohort**,
demonstrating digital transformation thinking, clean architecture, and
practical MVP execution.
