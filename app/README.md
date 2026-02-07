Project Structure Created

Physical and Chemical Metrology/
├── docker-compose.yml          # PostgreSQL + Redis containers
├── requirements.txt            # Python dependencies
├── .env / .env.example         # Environment configuration
├── run.py                      # Application entry point
├── app/
│   ├── __init__.py            # Flask app factory
│   ├── config.py              # Configuration
│   ├── models/                # Database models (5 files)
│   ├── services/              # Business logic (5 files)
│   ├── api/                   # REST endpoints (8 files)
│   └── utils/                 # Utilities (3 files)
└── tests/                     # Unit tests (6 files)
Key Features Implemented
Feature	Description
GUM Calculator	Combined/expanded uncertainty, sensitivity coefficients, Welch-Satterthwaite
Type A Evaluation	Statistical analysis, pooled std, Grubbs/Dixon outlier tests
Type B Evaluation	Rectangular, triangular, normal, U-shaped, trapezoidal distributions
Monte Carlo	Up to 1M iterations, correlated inputs, coverage intervals
Calibration	Instrument management, certificates, traceability, due date tracking
Reports	PDF/Excel uncertainty budgets, calibration certificates
Visualization	Pareto charts, histograms, control charts, correlation matrices
To Run the System

# 1. Start PostgreSQL in Docker
docker-compose up -d

# 2. Create virtual environment & install dependencies
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# 3. Initialize database
flask db init
flask db migrate -m "Initial"
flask db upgrade

# 4. Run Flask
flask run --debug
The API will be available at http://localhost:5000.



# API

/
/api/v1/
/api/v1/calibration/certificates
/api/v1/calibration/certificates
/api/v1/calibration/certificates/<int:calibration_id>
/api/v1/calibration/due-dates
/api/v1/calibration/instruments
/api/v1/calibration/instruments
/api/v1/calibration/instruments/<int:instrument_id>
/api/v1/calibration/instruments/<int:instrument_id>
/api/v1/calibration/instruments/<int:instrument_id>
/api/v1/calibration/traceability/<int:instrument_id>
/api/v1/measurements
/api/v1/measurements
/api/v1/measurements/<int:measurement_id>
/api/v1/measurements/<int:measurement_id>
/api/v1/measurements/<int:measurement_id>
/api/v1/measurements/<int:measurement_id>/add-values
/api/v1/monte-carlo/compare-gum
/api/v1/monte-carlo/distributions
/api/v1/monte-carlo/results/<int:calculation_id>
/api/v1/monte-carlo/simulate
/api/v1/reports
/api/v1/reports/<int:report_id>
/api/v1/reports/<int:report_id>/download
/api/v1/reports/calibration-certificate
/api/v1/reports/monte-carlo
/api/v1/reports/uncertainty-budget
/api/v1/type-a/evaluate
/api/v1/type-a/outliers
/api/v1/type-a/pooled
/api/v1/type-a/repeatability
/api/v1/type-a/statistics/<int:measurement_id>
/api/v1/type-b/combine
/api/v1/type-b/distributions
/api/v1/type-b/evaluate
/api/v1/type-b/from-calibration
/api/v1/type-b/from-resolution
/api/v1/type-b/from-specification
/api/v1/uncertainty/calculate
/api/v1/uncertainty/calculations
/api/v1/uncertainty/calculations/<int:calculation_id>
/api/v1/uncertainty/calculations/<int:calculation_id>/budget
/api/v1/uncertainty/coverage-factors
/api/v1/uncertainty/expanded
/api/v1/uncertainty/sensitivity-coefficients
/api/v1/uncertainty/welch-satterthwaite
/api/v1/visualization/comparison-bar
/api/v1/visualization/contribution-pie/<int:calculation_id>
/api/v1/visualization/control-chart/<int:measurement_id>
/api/v1/visualization/correlation-matrix
/api/v1/visualization/histogram/<int:calculation_id>
/api/v1/visualization/pareto/<int:calculation_id>
/api/v1/visualization/time-series/<int:measurement_id>
/health
/static/<path:filename>