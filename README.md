# Metrology Uncertainty Management System

A full-stack web application for managing, calculating, and analyzing measurement uncertainties in physical and chemical metrology, following the GUM (Guide to the Expression of Uncertainty in Measurement) international standard.

## Features

- **GUM Uncertainty Calculation** — Combined and expanded uncertainty with sensitivity coefficients, coverage factors, and Welch-Satterthwaite effective degrees of freedom
- **Type A Evaluation** — Statistical analysis of repeated measurements, pooled standard deviation, outlier detection (Grubbs & Dixon Q tests), repeatability analysis
- **Type B Evaluation** — Support for rectangular, triangular, normal, U-shaped, and trapezoidal distributions; specification parsing and calibration certificate extraction
- **Monte Carlo Simulation** — Numerical uncertainty propagation with 7 distribution types, correlated inputs, up to 1M iterations, and GUM comparison
- **Calibration Management** — Instrument tracking, calibration certificates, due date management, and metrological traceability chains
- **Report Generation** — PDF and Excel uncertainty budgets, calibration certificates, and Monte Carlo reports with charts
- **Visualization** — Pareto charts, histograms, control charts, correlation matrices, and contribution pie charts

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Flask 3.0, SQLAlchemy, Marshmallow |
| Frontend | React 19, Vite, TailwindCSS, Recharts |
| Database | PostgreSQL 15 |
| Cache/Queue | Redis 7 (optional, for Celery tasks) |
| Scientific | NumPy, SciPy, Pandas, Matplotlib, Seaborn |
| Reports | ReportLab (PDF), OpenPyXL (Excel) |
| Infrastructure | Docker Compose |

## Prerequisites

- Python 3.8+
- Node.js 16+
- Docker & Docker Compose

## Getting Started

### 1. Start database services

```bash
docker-compose up -d
```

This starts PostgreSQL and Redis containers.

### 2. Set up the backend

```bash
python -m venv venv

# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure environment

Copy `.env.example` to `.env` and adjust values as needed:

```
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-change-in-production
DATABASE_URL=postgresql+psycopg://metrology:metrology@localhost:5432/metrology_db
REDIS_URL=redis://localhost:6379/0
REPORTS_FOLDER=reports
```

### 4. Initialize the database

```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

### 5. Run the backend

```bash
flask run --debug
```

The API will be available at `http://localhost:5000`.

### 6. Run the frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend will be available at `http://localhost:5173`.

## API Overview

The REST API is organized under `/api/v1/` with the following resource groups:

| Resource | Endpoints | Description |
|----------|-----------|-------------|
| `/uncertainty` | 8 | GUM calculation, expanded uncertainty, sensitivity coefficients |
| `/type-a` | 5 | Statistical evaluation, outlier detection, repeatability |
| `/type-b` | 6 | Distribution-based evaluation, specification parsing |
| `/monte-carlo` | 4 | Simulation, GUM comparison, distribution info |
| `/measurements` | 5 | CRUD operations for measurement data |
| `/calibration` | 4 | Instruments, certificates, traceability |
| `/reports` | 4 | PDF/Excel generation and download |
| `/visualization` | 7 | Chart data for Pareto, histograms, control charts |

Health check: `GET /health`

## Testing

```bash
pytest tests/
pytest tests/ -v               # verbose output
pytest tests/test_gum.py       # run a specific test file
```

## Project Structure

```
├── app/
│   ├── __init__.py             # Flask app factory
│   ├── config.py               # Dev/Test/Prod configuration
│   ├── models/                 # SQLAlchemy database models
│   ├── services/               # Business logic (GUM, Type A/B, Monte Carlo, Reports)
│   ├── api/                    # REST API endpoints
│   └── utils/                  # Validators, distribution helpers
├── frontend/
│   ├── src/
│   │   ├── pages/              # Dashboard, Calculator, Monte Carlo, Calibration, Reports
│   │   ├── components/         # UI components
│   │   ├── services/           # API client modules
│   │   └── utils/              # Metrology calculation helpers
│   └── vite.config.js
├── migrations/                 # Database migrations
├── tests/                      # Unit and E2E tests
├── reports/                    # Generated report output
├── docker-compose.yml          # PostgreSQL + Redis
├── requirements.txt            # Python dependencies
└── run.py                      # Application entry point
```

## License

All rights reserved.
