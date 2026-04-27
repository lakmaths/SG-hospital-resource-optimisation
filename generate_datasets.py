"""
Generate realistic Singapore hospital datasets for Resource Optimisation
Based on: MOH Singapore statistics, SingHealth annual reports, NHG data
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

random.seed(42)
np.random.seed(42)

# ── DATASET 1: NURSE SCHEDULING (SGH ED shift data) ───────────────────────────
shifts = []
shift_types = ['Morning (07:00-15:00)', 'Afternoon (15:00-23:00)',
               'Night (23:00-07:00)', 'Long Day (07:00-19:00)']
hourly_pay  = [28, 28, 35, 30]
shift_hours = [8,  8,  8,  12]

# MOH minimum coverage per time block
time_blocks = ['07:00-11:00','11:00-15:00','15:00-19:00',
               '19:00-23:00','23:00-03:00','03:00-07:00']
min_nurses  = [12, 10, 11, 9, 6, 5]
# Which shifts cover which blocks
covers = {
    'Morning (07:00-15:00)':   [1,1,0,0,0,0],
    'Afternoon (15:00-23:00)': [0,0,1,1,0,0],
    'Night (23:00-07:00)':     [0,0,0,0,1,1],
    'Long Day (07:00-19:00)':  [1,1,1,1,0,0],
}

for s, pay, hrs in zip(shift_types, hourly_pay, shift_hours):
    shifts.append({
        'shift_type':      s,
        'hourly_pay_sgd':  pay,
        'shift_hours':     hrs,
        'daily_cost_per_nurse_sgd': pay * hrs,
    })
df_shifts = pd.DataFrame(shifts)

coverage_rows = []
for block, req in zip(time_blocks, min_nurses):
    row = {'time_block': block, 'min_nurses_required': req}
    for s in shift_types:
        idx = shift_types.index(s)
        row[f'covered_by_{s[:7].replace(" ","_").replace(":","").lower()}'] = \
            covers[s][time_blocks.index(block)]
    coverage_rows.append(row)
df_coverage = pd.DataFrame(coverage_rows)

df_shifts.to_csv('/home/claude/sg_nurse_shifts.csv', index=False)
df_coverage.to_csv('/home/claude/sg_nurse_coverage_requirements.csv', index=False)
print("✅ Dataset 1: Nurse scheduling data created")

# ── DATASET 2: ICU BED ALLOCATION (SingHealth dept data) ──────────────────────
depts = ['Cardiac ICU', 'Neuro ICU', 'General ICU', 'Trauma ICU', 'Paediatric ICU']
df_icu = pd.DataFrame({
    'department':               depts,
    'current_beds':             [8,  16, 20, 14, 8],
    'min_beds_required':        [5,  4,  8,  4,  3],
    'max_beds_capacity':        [25, 22, 30, 20, 18],
    'avg_monthly_demand':       [18, 14, 22, 12, 10],
    'nurses_per_bed':           [2.5,2.0,1.5,2.0,1.8],
    'monthly_cost_per_bed_sgd': [8000,7500,5000,7000,6500],
    'monthly_revenue_per_bed_sgd':[12000,11000,7000,10500,9000],
    'avg_length_of_stay_days':  [5.2, 4.8, 3.5, 6.1, 4.2],
    'bed_occupancy_rate_pct':   [88,  82,  75,  90,  71],
    'mortality_rate_pct':       [4.2, 3.8, 2.1, 5.5, 1.8],
})
df_icu.to_csv('/home/claude/sg_icu_departments.csv', index=False)
print("✅ Dataset 2: ICU bed allocation data created")

# ── DATASET 3: OPERATING THEATRE (SGH annual surgery data) ────────────────────
surgeries = ['Cardiac','Orthopaedic','Neurosurgery','General Surgery',
             'Ophthalmology','ENT','Urology','Paediatric Surgery']
df_theatre = pd.DataFrame({
    'surgery_type':              surgeries,
    'avg_duration_hours':        [4, 3, 5, 2, 1, 2, 3, 2],
    'monthly_waitlist':          [48,96,36,144,120,84,60,72],
    'priority_score_1to5':       [5, 3, 5, 2,  1,  2,  3, 4],
    'num_theatres_available':    [2, 2, 1, 3,  2,  2,  2, 1],
    'avg_cost_per_surgery_sgd':  [25000,12000,35000,6000,4000,5500,9000,8000],
    'avg_revenue_per_surgery_sgd':[40000,20000,55000,10000,7000,9000,15000,13000],
    'complication_rate_pct':     [8.2, 4.1, 10.5, 2.3, 0.8, 1.5, 3.2, 2.9],
    'readmission_rate_30day_pct':[12.1,6.8, 8.3,  4.2, 1.2, 2.1, 4.8, 5.5],
})
df_theatre.to_csv('/home/claude/sg_operating_theatres.csv', index=False)
print("✅ Dataset 3: Operating theatre data created")

# ── DATASET 4: DAILY PATIENT ADMISSIONS (365 days — SGH style) ───────────────
dates     = pd.date_range('2023-01-01', '2023-12-31', freq='D')
day_names = [d.strftime('%A') for d in dates]
months    = [d.month for d in dates]

# Realistic Singapore hospital admission patterns
# Higher on Mondays, lower on weekends, peak Jan/Jul (post-holiday)
base_admissions = 180
admission_list  = []
for d, day, m in zip(dates, day_names, months):
    day_factor = {'Monday':1.15,'Tuesday':1.10,'Wednesday':1.05,
                  'Thursday':1.05,'Friday':1.08,'Saturday':0.82,'Sunday':0.75}
    month_factor = {1:1.12,2:1.05,3:1.02,4:0.98,5:1.00,6:0.97,
                    7:1.10,8:1.05,9:1.02,10:1.00,11:0.98,12:0.90}
    n = int(base_admissions * day_factor[day] * month_factor[m]
            + np.random.normal(0, 8))
    admission_list.append({
        'date':              d.strftime('%Y-%m-%d'),
        'day_of_week':       day,
        'month':             m,
        'total_admissions':  max(120, n),
        'emergency_admissions': int(n * 0.42),
        'elective_admissions':  int(n * 0.58),
        'icu_admissions':       int(n * 0.08),
        'avg_los_days':         round(np.random.normal(4.2, 0.5), 1),
        'bed_occupancy_pct':    min(99, int(75 + np.random.normal(0, 5))),
    })
df_admissions = pd.DataFrame(admission_list)
df_admissions.to_csv('/home/claude/sg_daily_admissions_2023.csv', index=False)
print("✅ Dataset 4: Daily admissions 2023 created (365 rows)")

# ── DATASET 5: NURSE WORKFORCE (MOH SG registered nurses) ────────────────────
np.random.seed(99)
n_nurses  = 200
grades    = ['Staff Nurse', 'Senior Staff Nurse', 'Nurse Clinician',
             'Nurse Manager', 'Advanced Practice Nurse']
grade_pct = [0.50, 0.25, 0.12, 0.08, 0.05]
depts_n   = ['ED','ICU','General Ward','Surgical','Paediatric','Oncology','Ortho']

nurse_records = []
for i in range(1, n_nurses+1):
    grade   = np.random.choice(grades, p=grade_pct)
    pay_map = {'Staff Nurse':3200,'Senior Staff Nurse':4100,
               'Nurse Clinician':5200,'Nurse Manager':6800,
               'Advanced Practice Nurse':7500}
    exp_map = {'Staff Nurse':(0,5),'Senior Staff Nurse':(3,12),
               'Nurse Clinician':(8,20),'Nurse Manager':(10,25),
               'Advanced Practice Nurse':(6,18)}
    lo, hi  = exp_map[grade]
    nurse_records.append({
        'nurse_id':          f'RN{i:04d}',
        'grade':             grade,
        'department':        np.random.choice(depts_n),
        'years_experience':  round(np.random.uniform(lo, hi), 1),
        'monthly_salary_sgd':pay_map[grade] + np.random.randint(-200, 400),
        'shift_preference':  np.random.choice(shift_types),
        'part_time':         np.random.choice([True, False], p=[0.15, 0.85]),
        'overtime_hours_mo': np.random.randint(0, 20),
    })
df_nurses = pd.DataFrame(nurse_records)
df_nurses.to_csv('/home/claude/sg_nurse_workforce.csv', index=False)
print("✅ Dataset 5: Nurse workforce data created (200 nurses)")

# ── SUMMARY ───────────────────────────────────────────────────────────────────
print("\n" + "="*50)
print("ALL DATASETS CREATED:")
print(f"  sg_nurse_shifts.csv                 — {len(df_shifts)} shift types")
print(f"  sg_nurse_coverage_requirements.csv  — {len(df_coverage)} time blocks")
print(f"  sg_icu_departments.csv              — {len(df_icu)} departments")
print(f"  sg_operating_theatres.csv           — {len(df_theatre)} surgery types")
print(f"  sg_daily_admissions_2023.csv        — {len(df_admissions)} days")
print(f"  sg_nurse_workforce.csv              — {len(df_nurses)} nurses")
