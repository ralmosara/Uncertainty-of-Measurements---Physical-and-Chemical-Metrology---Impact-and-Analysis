# Metrology System Implementation Plan

## Goal Description
Build a modern **React Frontend** for the existing Python/Flask Metrology Backend.
The system currently has a robust backend for GUM and Monte Carlo simulations.
Based on the provided PDFs, the system must also support **Test Uncertainty Ratio (TUR)** analysis and **Bias Correction** handling.

## User Review Required
- [ ] **Frontend Stack**: React (Vite) + Tailwind CSS + Recharts.
- [ ] **New Features**: TUR Calculator (Unit Under Test vs Reference Standard).
- [ ] **Compliance**: Ensure reports flag TUR < 4:1 (common industry standard mentioned in PDFs).

## Proposed Changes

### 1. Frontend Application (New)
**Location**: `frontend/`
- **Tech Stack**: React 18, Vite, Tailwind CSS, Axios, Recharts.
- **Pages**:
    - **Dashboard**: Overview.
    - **Uncertainty Calculator**: GUM methodology.
    - **Calibration & TUR**:
        - Input: UUT Tolerance, Reference Uncertainty.
        - Output: TUR value, Risk Analysis (False Accept/Reject).
    - **Monte Carlo**: Simulation interface.
    - **Reports**: PDF generation.

### 2. Backend Enhancements
**Location**: `app/`
- **TUR Service**: Start a new service `app/services/tur_analysis.py` if not present.
- **API**: Expose TUR calculation endpoint.

## Verification Plan

### Automated Tests
- **Frontend**: Unit tests for TUR logic (if client-side) or API integration tests.
- **Backend**: `pytest` for new TUR service.

### Manual Verification
1.  **TUR Check**:
    - Enter UUT Tolerance = 10 units.
    - Enter Reference Uncertainty = 2 units.
    - Verify TUR = 5:1 (Pass).
2.  **Report**:
    - Generate a calibration certificate.
    - Verify TUR and Decision Rule are printed.
