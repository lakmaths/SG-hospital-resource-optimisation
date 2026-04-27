# 🏥 Singapore Hospital Resource Optimisation

> **Linear Programming & Integer Programming using Python (PuLP)**
>
> *Lakshmi C · lakrohid@gmail.com*

---

## 📌 Project Overview

This project solves **3 real-world hospital resource optimisation problems** using Linear Programming (LP) and Integer Programming (IP), applied to Singapore hospital operational data based on MOH statistics, SingHealth annual reports, and NHG operational data.

**Connected Research:**
> Lakshmi C. *Application of queueing theory in health care: a literature review.*
> Journal of Operations Research for Health Care, 2(1–2), 25–39, 2013.
> https://doi.org/10.1016/j.orhc.2013.03

---

## 📊 Dashboard Preview

![Resource Optimisation Dashboard](sg_resource_optimisation_dashboard.png)

![Sensitivity Analysis](sg_optimisation_sensitivity.png)

---

## 🔢 Problems Solved

| # | Problem | Objective | Result |
|---|---------|-----------|--------|
| 1 | **Nurse Scheduling** | Minimise daily staffing cost | SGD 5,864/day |
| 2 | **ICU Bed Allocation** | Maximise monthly revenue | SGD 199,500 profit/month |
| 3 | **Theatre Scheduling** | Maximise surgical throughput | 100% theatre utilisation |

---

## 📁 Datasets (Singapore-based)

| File | Description | Rows |
|------|-------------|------|
| `sg_nurse_shifts.csv` | Shift types, pay rates, hours | 4 |
| `sg_nurse_coverage_requirements.csv` | MOH minimum nurse coverage per time block | 6 |
| `sg_icu_departments.csv` | ICU dept bed parameters, costs, revenue | 5 |
| `sg_operating_theatres.csv` | Surgery types, duration, demand, revenue | 8 |
| `sg_daily_admissions_2023.csv` | Daily hospital admissions — full year 2023 | 365 |
| `sg_nurse_workforce.csv` | Nurse workforce grades, pay, experience | 200 |

---

## 📈 Key Results

### Problem 1 — Nurse Scheduling
- **18 nurses** optimally deployed across 4 shifts
- **SGD 5,864/day** total nursing cost
- All **6 MOH time-block coverage requirements** met ✅

### Problem 2 — ICU Bed Allocation
- **61 beds** allocated across 5 departments
- **SGD 625,000/month** revenue · **SGD 199,500/month** profit
- **Neuro ICU** (22 beds) and **Trauma ICU** (20 beds) are highest revenue generators

### Problem 3 — Theatre Scheduling
- **100% theatre utilisation** achieved
- **15 surgeries** scheduled across 5 operating theatres in one day
- Priority-weighted scheduling ensures most critical cases are served first

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| **Python 3.10+** | Core language |
| **PuLP** | Linear & integer programming solver (CBC) |
| **Pandas** | Data loading and manipulation |
| **NumPy** | Numerical computation |
| **Matplotlib** | Dashboard visualisation |

---

## 📁 Repository Structure

```
sg-hospital-resource-optimisation/
│
├── sg_resource_optimisation.ipynb         # Jupyter notebook
├── sg_resource_optimisation.py            # Python script
├── generate_datasets.py                   # Dataset generator
│
├── sg_resource_optimisation_dashboard.png # Main dashboard
├── sg_optimisation_sensitivity.png        # Sensitivity analysis
│
├── sg_nurse_shifts.csv                    # Dataset 1
├── sg_nurse_coverage_requirements.csv     # Dataset 2
├── sg_icu_departments.csv                 # Dataset 3
├── sg_operating_theatres.csv              # Dataset 4
├── sg_daily_admissions_2023.csv           # Dataset 5
├── sg_nurse_workforce.csv                 # Dataset 6
│
├── nurse_scheduling_results.csv           # Problem 1 results
├── icu_allocation_results.csv             # Problem 2 results
├── theatre_scheduling_results.csv         # Problem 3 results
└── README.md
```

---

## 🚀 How to Run

### Option A — Google Colab (recommended)
1. Go to [colab.research.google.com](https://colab.research.google.com)
2. Click **File → Upload notebook**
3. Upload `sg_resource_optimisation.ipynb`
4. Upload all CSV dataset files
5. Click **Runtime → Run all**

### Option B — Run locally
```bash
git clone https://github.com/lakrohid/sg-hospital-resource-optimisation.git
cd sg-hospital-resource-optimisation
pip install pulp pandas numpy matplotlib
python sg_resource_optimisation.py
```

---

## 📊 Data Sources

| Source | Description |
|--------|-------------|
| MOH Singapore Health Facts 2023 | Bed counts, nurse ratios, admission statistics |
| SingHealth Annual Report 2022/23 | ICU department revenue and cost benchmarks |
| NHG Annual Report 2023 | Operating theatre utilisation data |
| MOH Nursing Workforce Statistics | Nurse grades, pay scales, shift patterns |

---

## 🔗 Related Projects

- 🏥 [Singapore Hospital ED Simulation](https://github.com/lakrohid/sg-hospital-patient-flow-simulation) — Queueing theory simulation (Project 1)
- 🦟 [Singapore Disease Surveillance Dashboard](https://github.com/lakrohid/SG-Disease-Surveillance-dashboard) — MOH disease analytics (Project 2)

---

## 👩‍💻 About the Author

**Lakshmi C**

Postdoctoral Research Fellow, Nanyang Technological University, Singapore (2011–2012). Published researcher in healthcare operations research.

- 📧 lakrohid@gmail.com
- 🔗 [LinkedIn](https://www.linkedin.com/in/c-lakshmi/)
- 💻 [GitHub](https://github.com/lakrohid)

---

## 📄 License

Open-source under the [MIT License](LICENSE).

---
*If you find this project useful, please ⭐ star the repository!*
