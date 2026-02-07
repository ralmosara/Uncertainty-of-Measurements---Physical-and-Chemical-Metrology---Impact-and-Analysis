import requests
import json
import time

BASE_URL = "http://localhost:5000/api/v1"

def test_gum_calculation():
    print("Testing GUM Calculation...")
    payload = {
        "name": "E2E Test GUM",
        "components": [
            {
                "name": "Input A",
                "standard_uncertainty": 0.1,
                "value": 0.1,  # Added value
                "sensitivity_coefficient": 1.0,
                "degrees_of_freedom": 50,
                "distribution": "Normal"
            },
            {
                "name": "Input B",
                "standard_uncertainty": 0.2,
                "value": 0.2,  # Added value
                "sensitivity_coefficient": 1.0,
                "degrees_of_freedom": 50,
                "distribution": "Normal"
            }
        ],
        "coverage_probability": 0.95,
        "save": True
    }
    
    response = requests.post(f"{BASE_URL}/uncertainty/calculate", json=payload)
    if response.status_code == 200:
        data = response.json()['data']
        print(f"✅ GUM Calculation Success. ID: {data.get('id')}")
        return data.get('id')
    else:
        print(f"❌ GUM Calculation Failed: {response.text}")
        return None

def test_monte_carlo_simulation():
    print("\nTesting Monte Carlo Simulation...")
    payload = {
        "formula": "x + y",
        "variables": {
            "x": {"distribution": "normal", "mean": 10, "std": 0.1},
            "y": {"distribution": "normal", "mean": 5, "std": 0.05}
        },
        "iterations": 1000,
        "save": True
    }
    
    response = requests.post(f"{BASE_URL}/monte-carlo/simulate", json=payload)
    if response.status_code == 200:
        data = response.json()['data']
        print(f"✅ Monte Carlo Simulation Success. ID: {data.get('id')}")
        return data.get('id')
    else:
        print(f"❌ Monte Carlo Simulation Failed: {response.text}")
        return None

def test_report_generation(calc_id, report_type):
    print(f"\nTesting Report Generation ({report_type})...")
    endpoint = "/reports/uncertainty-budget" if report_type == "uncertainty_budget" else "/reports/monte-carlo"
    payload = {
        "calculation_id": calc_id,
        "format": "pdf",
        "filename": f"e2e_test_{report_type}"
    }
    
    response = requests.post(f"{BASE_URL}{endpoint}", json=payload)
    if response.status_code == 200:
        data = response.json()['data']
        print(f"✅ Report Generation Success. Report ID: {data.get('report_id')}, Path: {data.get('file_path')}")
        return data.get('report_id')
    else:
        print(f"❌ Report Generation Failed: {response.text}")
        return None

if __name__ == "__main__":
    print("Starting End-to-End Backend Verification...")
    try:
        gum_id = test_gum_calculation()
        mc_id = test_monte_carlo_simulation()
        
        if gum_id:
            test_report_generation(gum_id, "uncertainty_budget")
            
        if mc_id:
            test_report_generation(mc_id, "monte_carlo")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Ensure backend server is running on localhost:5000")
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
