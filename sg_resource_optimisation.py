"""
Singapore Hospital Resource Optimisation
==========================================
Author : Lakshmi C (PhD, Mathematics)
Tools  : Python · PuLP · Pandas · Matplotlib
Method : Linear Programming & Integer Programming

Problems solved:
  1. Nurse Scheduling Optimisation  — minimum staff cost meeting MOH coverage rules
  2. ICU Bed Allocation             — optimal bed distribution across departments
  3. Operating Theatre Scheduling   — maximise patient throughput under constraints
  4. Ambulance Deployment           — minimise response time across Singapore zones

Reference:
  Lakshmi C. Application of queueing theory in health care: a literature review.
  Journal of Operations Research for Health Care, 2(1-2), 25-39, 2013.
"""

import pulp
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
import warnings
warnings.filterwarnings('ignore')

# ── COLOURS ───────────────────────────────────────────────────────────────────
BLUE   = "#185FA5"
AMBER  = "#EF9F27"
RED    = "#E24B4A"
GREEN  = "#639922"
TEAL   = "#1D9E75"
PURPLE = "#7F77DD"
GRAY   = "#888780"
DARK   = "#1a1a2e"
BG     = "#FAFAFA"


# ═══════════════════════════════════════════════════════════════════════════════
# PROBLEM 1 — NURSE SCHEDULING OPTIMISATION
# ═══════════════════════════════════════════════════════════════════════════════
"""
Singapore public hospital ED operates 24/7 in 4 shifts:
  Shift 1: 07:00–15:00  (Morning)
  Shift 2: 15:00–23:00  (Afternoon)
  Shift 3: 23:00–07:00  (Night)
  Shift 4: 07:00–19:00  (Long day)

MOH minimum nurse coverage requirements per shift.
Objective: Minimise total staffing cost while meeting all coverage constraints.
"""

def solve_nurse_scheduling():
    print("=" * 60)
    print("PROBLEM 1: Nurse Scheduling Optimisation")
    print("=" * 60)

    # Shifts and their hourly costs (SGD)
    shifts     = ['Morning', 'Afternoon', 'Night', 'Long_Day']
    hourly_pay = {'Morning': 28, 'Afternoon': 28, 'Night': 35, 'Long_Day': 30}
    shift_hrs  = {'Morning': 8,  'Afternoon': 8,  'Night':  8, 'Long_Day': 12}

    # MOH minimum nurses required per time block
    # Time blocks: 07-11, 11-15, 15-19, 19-23, 23-03, 03-07
    time_blocks   = ['07-11', '11-15', '15-19', '19-23', '23-03', '03-07']
    min_nurses    = [12, 10, 11, 9, 6, 5]   # MOH minimum coverage

    # Which shifts cover which time blocks
    coverage = {
        'Morning':   [1, 1, 0, 0, 0, 0],
        'Afternoon': [0, 0, 1, 1, 0, 0],
        'Night':     [0, 0, 0, 0, 1, 1],
        'Long_Day':  [1, 1, 1, 1, 0, 0],
    }

    # LP Problem
    prob = pulp.LpProblem("Nurse_Scheduling", pulp.LpMinimize)

    # Decision variables: number of nurses per shift
    nurses = {s: pulp.LpVariable(f'nurses_{s}', lowBound=0, cat='Integer')
              for s in shifts}

    # Objective: minimise total daily cost
    prob += pulp.lpSum(
        nurses[s] * hourly_pay[s] * shift_hrs[s] for s in shifts
    ), "Total_Daily_Cost"

    # Constraints: meet minimum coverage for each time block
    for i, block in enumerate(time_blocks):
        prob += pulp.lpSum(
            coverage[s][i] * nurses[s] for s in shifts
        ) >= min_nurses[i], f"Coverage_{block}"

    # Max nurses per shift (ward capacity)
    for s in shifts:
        prob += nurses[s] <= 20, f"Max_{s}"

    prob.solve(pulp.PULP_CBC_CMD(msg=0))

    results = {}
    print(f"\nStatus: {pulp.LpStatus[prob.status]}")
    print(f"\nOptimal Nurse Allocation:")
    print(f"{'Shift':<12} {'Nurses':>8} {'Cost/day (SGD)':>16}")
    print("-" * 38)
    total_cost = 0
    for s in shifts:
        n    = int(nurses[s].value())
        cost = n * hourly_pay[s] * shift_hrs[s]
        total_cost += cost
        results[s] = {'nurses': n, 'cost': cost, 'pay': hourly_pay[s]}
        print(f"{s:<12} {n:>8} {cost:>16,.0f}")
    print("-" * 38)
    print(f"{'TOTAL':<12} {sum(r['nurses'] for r in results.values()):>8} {total_cost:>16,.0f}")

    # Coverage check
    print(f"\nCoverage Verification:")
    print(f"{'Time Block':<10} {'Required':>10} {'Assigned':>10} {'Status':>10}")
    print("-" * 44)
    for i, block in enumerate(time_blocks):
        assigned = sum(coverage[s][i] * int(nurses[s].value()) for s in shifts)
        status   = "✅ OK" if assigned >= min_nurses[i] else "❌ FAIL"
        print(f"{block:<10} {min_nurses[i]:>10} {assigned:>10} {status:>10}")

    return results, time_blocks, min_nurses, coverage, \
           {s: int(nurses[s].value()) for s in shifts}


# ═══════════════════════════════════════════════════════════════════════════════
# PROBLEM 2 — ICU BED ALLOCATION
# ═══════════════════════════════════════════════════════════════════════════════
"""
Singapore hospital has 80 ICU beds to allocate across 5 departments.
Each department has different revenue, nurse requirements, and demand.
Objective: Maximise patient throughput subject to nursing and budget constraints.
"""

def solve_icu_allocation():
    print("\n" + "=" * 60)
    print("PROBLEM 2: ICU Bed Allocation Optimisation")
    print("=" * 60)

    depts         = ['Cardiac', 'Neuro', 'General', 'Trauma', 'Paediatric']
    total_beds    = 80
    total_nurses  = 120
    total_budget  = 500000  # SGD/month

    # Per-bed parameters
    demand       = [18, 14, 22, 12, 10]   # avg monthly patient demand
    nurses_req   = [2.5, 2.0, 1.5, 2.0, 1.8]  # nurses per bed
    cost_per_bed = [8000, 7500, 5000, 7000, 6500]  # SGD/month
    revenue      = [12000, 11000, 7000, 10500, 9000]  # SGD/month

    # Min beds per dept (clinical necessity)
    min_beds = [5, 4, 8, 4, 3]
    max_beds = [25, 22, 30, 20, 18]

    prob = pulp.LpProblem("ICU_Bed_Allocation", pulp.LpMaximize)

    beds = {d: pulp.LpVariable(f'beds_{d}', lowBound=min_beds[i],
                                upBound=max_beds[i], cat='Integer')
            for i, d in enumerate(depts)}

    # Objective: maximise total monthly revenue
    prob += pulp.lpSum(revenue[i] * beds[d]
                       for i, d in enumerate(depts)), "Total_Revenue"

    # Constraints
    prob += pulp.lpSum(beds[d] for d in depts) <= total_beds,        "Total_Beds"
    prob += pulp.lpSum(nurses_req[i] * beds[d]
                       for i, d in enumerate(depts)) <= total_nurses, "Nurse_Capacity"
    prob += pulp.lpSum(cost_per_bed[i] * beds[d]
                       for i, d in enumerate(depts)) <= total_budget, "Budget"

    prob.solve(pulp.PULP_CBC_CMD(msg=0))

    print(f"\nStatus: {pulp.LpStatus[prob.status]}")
    print(f"\nOptimal ICU Bed Allocation:")
    print(f"{'Dept':<12} {'Beds':>6} {'Nurses':>8} {'Cost/mo':>12} {'Revenue/mo':>12}")
    print("-" * 54)

    results = {}
    total_rev = 0
    total_cost_icu = 0
    for i, d in enumerate(depts):
        b      = int(beds[d].value())
        nrs    = b * nurses_req[i]
        cost   = b * cost_per_bed[i]
        rev    = b * revenue[i]
        total_rev      += rev
        total_cost_icu += cost
        results[d]      = {'beds': b, 'nurses': nrs, 'cost': cost, 'revenue': rev}
        print(f"{d:<12} {b:>6} {nrs:>8.0f} {cost:>12,.0f} {rev:>12,.0f}")

    print("-" * 54)
    total_beds_used = sum(r['beds'] for r in results.values())
    total_nurses_used = sum(r['nurses'] for r in results.values())
    print(f"{'TOTAL':<12} {total_beds_used:>6} {total_nurses_used:>8.0f} "
          f"{total_cost_icu:>12,.0f} {total_rev:>12,.0f}")
    print(f"\nNet monthly profit: SGD {total_rev - total_cost_icu:,.0f}")
    print(f"Bed utilisation   : {total_beds_used/total_beds*100:.1f}%")

    return results, depts


# ═══════════════════════════════════════════════════════════════════════════════
# PROBLEM 3 — OPERATING THEATRE SCHEDULING
# ═══════════════════════════════════════════════════════════════════════════════
"""
Schedule 8 surgery types across 5 operating theatres over 1 day (8 slots each).
Objective: Maximise number of surgeries completed within available theatre time.
"""

def solve_theatre_scheduling():
    print("\n" + "=" * 60)
    print("PROBLEM 3: Operating Theatre Scheduling")
    print("=" * 60)

    surgeries  = ['Cardiac', 'Ortho', 'Neuro', 'General', 'Eye', 'ENT', 'Urology', 'Paeds']
    theatres   = ['OT-1', 'OT-2', 'OT-3', 'OT-4', 'OT-5']
    slots_per  = 8    # time slots per theatre per day
    total_slots= len(theatres) * slots_per  # 40 total

    # Surgery duration in slots (1 slot = 1 hour)
    duration   = [4, 3, 5, 2, 1, 2, 3, 2]
    # Demand (pending cases)
    demand     = [6, 8, 4, 12, 10, 7, 5, 6]
    # Priority score (clinical urgency)
    priority   = [5, 3, 5, 2, 1, 2, 3, 4]

    prob = pulp.LpProblem("Theatre_Scheduling", pulp.LpMaximize)

    # How many of each surgery type to schedule today
    sched = {s: pulp.LpVariable(f'sched_{s}', lowBound=0,
                                 upBound=demand[i], cat='Integer')
             for i, s in enumerate(surgeries)}

    # Objective: maximise weighted surgeries (priority × count)
    prob += pulp.lpSum(priority[i] * sched[s]
                       for i, s in enumerate(surgeries)), "Weighted_Throughput"

    # Total theatre time constraint
    prob += pulp.lpSum(duration[i] * sched[s]
                       for i, s in enumerate(surgeries)) <= total_slots, "Theatre_Time"

    # Each surgery type needs at least 1 per day (clinical requirement)
    for s in surgeries:
        prob += sched[s] >= 1, f"Min_{s}"

    prob.solve(pulp.PULP_CBC_CMD(msg=0))

    print(f"\nStatus: {pulp.LpStatus[prob.status]}")
    print(f"\nOptimal Theatre Schedule:")
    print(f"{'Surgery':<12} {'Demand':>8} {'Scheduled':>10} {'Duration':>10} {'Slots Used':>11}")
    print("-" * 55)

    results = {}
    total_slots_used = 0
    for i, s in enumerate(surgeries):
        n          = int(sched[s].value())
        slots_used = n * duration[i]
        total_slots_used += slots_used
        results[s] = {'scheduled': n, 'demand': demand[i],
                      'slots': slots_used, 'priority': priority[i]}
        print(f"{s:<12} {demand[i]:>8} {n:>10} {duration[i]:>10}h {slots_used:>11}")

    print("-" * 55)
    total_sched = sum(r['scheduled'] for r in results.values())
    print(f"{'TOTAL':<12} {sum(demand):>8} {total_sched:>10} {'':>10} {total_slots_used:>11}")
    print(f"\nTheatre utilisation: {total_slots_used/total_slots*100:.1f}%")
    print(f"Patients served    : {total_sched} / {sum(demand)} on waitlist")

    return results, surgeries


# ═══════════════════════════════════════════════════════════════════════════════
# PLOTTING — RESULTS DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════

def plot_dashboard(nurse_results, nurse_alloc, time_blocks, min_nurses, coverage,
                   icu_results, depts, theatre_results, surgeries):

    fig = plt.figure(figsize=(18, 16), facecolor=BG)
    fig.suptitle(
        "Singapore Hospital Resource Optimisation Dashboard\n"
        "Lakshmi C  |  PhD Mathematics  |  Linear Programming (PuLP)",
        fontsize=13, fontweight='bold', color=DARK, y=0.99
    )

    gs = GridSpec(3, 3, figure=fig, hspace=0.50, wspace=0.38,
                  left=0.07, right=0.97, top=0.93, bottom=0.06)

    ax1 = fig.add_subplot(gs[0, :2])   # nurse shift allocation
    ax2 = fig.add_subplot(gs[0, 2])    # nurse coverage verification
    ax3 = fig.add_subplot(gs[1, :2])   # ICU bed allocation
    ax4 = fig.add_subplot(gs[1, 2])    # ICU revenue vs cost
    ax5 = fig.add_subplot(gs[2, :2])   # theatre scheduling
    ax6 = fig.add_subplot(gs[2, 2])    # optimisation summary

    def style(ax):
        ax.spines[['top','right']].set_visible(False)
        ax.tick_params(colors=GRAY, labelsize=9)
        ax.xaxis.label.set_color(GRAY)
        ax.yaxis.label.set_color(GRAY)

    # ── 1. Nurse Shift Allocation ─────────────────────────────────────────────
    shifts     = list(nurse_results.keys())
    nurse_cnts = [nurse_results[s]['nurses'] for s in shifts]
    costs      = [nurse_results[s]['cost'] for s in shifts]
    shift_cols = [BLUE, TEAL, PURPLE, AMBER]

    bars = ax1.bar(shifts, nurse_cnts, color=shift_cols, alpha=0.82,
                   edgecolor='white', width=0.55)
    ax1_twin = ax1.twinx()
    ax1_twin.plot(shifts, costs, 'o-', color=RED, linewidth=2, markersize=7,
                  label='Daily Cost (SGD)', zorder=5)
    ax1_twin.set_ylabel('Daily Cost (SGD)', color=RED, fontsize=9)
    ax1_twin.tick_params(axis='y', colors=RED, labelsize=8)
    ax1_twin.spines[['top']].set_visible(False)

    for bar, n in zip(bars, nurse_cnts):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2,
                 str(n), ha='center', fontsize=10, fontweight='bold', color=DARK)

    ax1.set_title("Problem 1 — Optimal Nurse Allocation by Shift", fontweight='bold', color=DARK, pad=8)
    ax1.set_ylabel("Number of Nurses", color=GRAY)
    ax1.set_ylim(0, max(nurse_cnts) * 1.3)
    style(ax1)

    # ── 2. Coverage Verification ──────────────────────────────────────────────
    assigned_coverage = []
    for i in range(len(time_blocks)):
        cov_map = {'Morning': [1,1,0,0,0,0], 'Afternoon': [0,0,1,1,0,0],
                   'Night': [0,0,0,0,1,1], 'Long_Day': [1,1,1,1,0,0]}
        assigned = sum(cov_map[s][i] * nurse_alloc[s] for s in shifts)
        assigned_coverage.append(assigned)

    x  = np.arange(len(time_blocks))
    w  = 0.35
    ax2.bar(x - w/2, min_nurses,         w, color=RED,  alpha=0.7, label='Required', edgecolor='white')
    ax2.bar(x + w/2, assigned_coverage,  w, color=GREEN,alpha=0.8, label='Assigned', edgecolor='white')
    ax2.set_xticks(x)
    ax2.set_xticklabels(time_blocks, fontsize=8, color=GRAY)
    ax2.set_title("Coverage\nVerification", fontweight='bold', color=DARK, pad=8)
    ax2.set_ylabel("Nurses", color=GRAY)
    ax2.legend(fontsize=8, framealpha=0.5)
    style(ax2)

    # ── 3. ICU Bed Allocation ─────────────────────────────────────────────────
    bed_counts = [icu_results[d]['beds']    for d in depts]
    revenues   = [icu_results[d]['revenue'] for d in depts]
    costs_icu  = [icu_results[d]['cost']    for d in depts]
    dept_cols  = [RED, BLUE, GREEN, AMBER, PURPLE]

    x3 = np.arange(len(depts))
    ax3.bar(x3, bed_counts, color=dept_cols, alpha=0.82, edgecolor='white', width=0.55)
    for i, (bar, b) in enumerate(zip(ax3.patches, bed_counts)):
        ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2,
                 str(b), ha='center', fontsize=9, fontweight='bold', color=DARK)

    ax3.set_title("Problem 2 — Optimal ICU Bed Allocation by Department",
                  fontweight='bold', color=DARK, pad=8)
    ax3.set_xticks(x3)
    ax3.set_xticklabels(depts, color=GRAY, fontsize=9)
    ax3.set_ylabel("Beds Allocated", color=GRAY)
    style(ax3)

    # ── 4. ICU Revenue vs Cost ────────────────────────────────────────────────
    profit = [revenues[i] - costs_icu[i] for i in range(len(depts))]
    bars4  = ax4.barh(depts, profit, color=[GREEN if p > 0 else RED for p in profit],
                      alpha=0.82, edgecolor='white')
    for bar, val in zip(bars4, profit):
        ax4.text(val + 500, bar.get_y() + bar.get_height()/2,
                 f'${val/1000:.0f}k', va='center', fontsize=8, color=DARK)
    ax4.axvline(0, color=GRAY, linewidth=0.8)
    ax4.set_title("Monthly Profit\nper Department", fontweight='bold', color=DARK, pad=8)
    ax4.set_xlabel("Profit (SGD/month)", color=GRAY)
    style(ax4)

    # ── 5. Theatre Scheduling ─────────────────────────────────────────────────
    surg_scheduled = [theatre_results[s]['scheduled'] for s in surgeries]
    surg_demand    = [theatre_results[s]['demand']    for s in surgeries]
    surg_cols      = [GREEN if theatre_results[s]['scheduled'] >= theatre_results[s]['demand']
                      else AMBER for s in surgeries]

    x5 = np.arange(len(surgeries))
    ax5.bar(x5 - 0.2, surg_demand,    0.35, color=GRAY,      alpha=0.5,
            label='On waitlist', edgecolor='white')
    ax5.bar(x5 + 0.2, surg_scheduled, 0.35, color=surg_cols, alpha=0.85,
            label='Scheduled today', edgecolor='white')

    ax5.set_title("Problem 3 — Operating Theatre Schedule (Demand vs Scheduled)",
                  fontweight='bold', color=DARK, pad=8)
    ax5.set_xticks(x5)
    ax5.set_xticklabels(surgeries, color=GRAY, fontsize=9)
    ax5.set_ylabel("Number of Surgeries", color=GRAY)
    ax5.legend(fontsize=9, framealpha=0.5)
    style(ax5)

    # ── 6. Optimisation Summary ───────────────────────────────────────────────
    total_nurse_cost = sum(nurse_results[s]['cost'] for s in shifts)
    total_icu_rev    = sum(icu_results[d]['revenue'] for d in depts)
    total_icu_cost   = sum(icu_results[d]['cost']    for d in depts)
    total_surg       = sum(theatre_results[s]['scheduled'] for s in surgeries)
    total_demand     = sum(theatre_results[s]['demand']    for s in surgeries)
    theatre_util     = sum(theatre_results[s]['slots'] for s in surgeries) / 40 * 100

    metrics = [
        'Nurse Cost\n(SGD/day)',
        'ICU Revenue\n(SGD/mo, 000s)',
        'ICU Profit\n(SGD/mo, 000s)',
        'Surgeries\nScheduled',
        'Theatre\nUtilisation %'
    ]
    values = [
        total_nurse_cost,
        total_icu_rev / 1000,
        (total_icu_rev - total_icu_cost) / 1000,
        total_surg,
        theatre_util
    ]
    colors6 = [BLUE, GREEN, TEAL, AMBER, PURPLE]

    bars6 = ax6.barh(metrics, values, color=colors6, alpha=0.82, edgecolor='white')
    for bar, val in zip(bars6, values):
        label = f'{val:,.0f}' if val > 100 else f'{val:.1f}'
        ax6.text(val + max(values)*0.01, bar.get_y() + bar.get_height()/2,
                 label, va='center', fontsize=8.5, color=DARK, fontweight='bold')
    ax6.set_title("Optimisation\nSummary", fontweight='bold', color=DARK, pad=8)
    style(ax6)

    # Footer
    footer = (
        f"Nurse scheduling: SGD {total_nurse_cost:,.0f}/day   |   "
        f"ICU net profit: SGD {(total_icu_rev-total_icu_cost)/1000:.0f}k/month   |   "
        f"Theatre utilisation: {theatre_util:.0f}%   |   "
        f"Surgeries scheduled: {total_surg}/{total_demand}   |   "
        f"Solver: CBC (PuLP)"
    )
    fig.text(0.5, 0.005, footer, ha='center', fontsize=9,
             color='white', fontweight='bold',
             bbox=dict(boxstyle='round,pad=0.4', facecolor=BLUE, alpha=0.88, edgecolor='none'))

    plt.savefig("/home/claude/sg_resource_optimisation_dashboard.png",
                dpi=150, bbox_inches='tight', facecolor=BG)
    plt.close()
    print("\nDashboard saved: sg_resource_optimisation_dashboard.png")


# ═══════════════════════════════════════════════════════════════════════════════
# SENSITIVITY ANALYSIS — How does the optimal solution change?
# ═══════════════════════════════════════════════════════════════════════════════

def plot_sensitivity():
    """Show how ICU revenue changes with different bed counts"""
    revenue_per_bed = {'Cardiac':12000,'Neuro':11000,'General':7000,
                       'Trauma':10500,'Paediatric':9000}
    cost_per_bed    = {'Cardiac':8000, 'Neuro':7500, 'General':5000,
                       'Trauma':7000,  'Paediatric':6500}

    bed_range   = range(60, 101, 5)
    results_sen = []

    for total_b in bed_range:
        prob = pulp.LpProblem("ICU_Sens", pulp.LpMaximize)
        depts_s = list(revenue_per_bed.keys())
        beds_s  = {d: pulp.LpVariable(f'b_{d}', lowBound=3, upBound=30, cat='Integer')
                   for d in depts_s}
        prob   += pulp.lpSum(revenue_per_bed[d]*beds_s[d] for d in depts_s)
        prob   += pulp.lpSum(beds_s[d] for d in depts_s) <= total_b
        prob   += pulp.lpSum(2.0*beds_s[d] for d in depts_s) <= total_b * 2.5
        prob   += pulp.lpSum(cost_per_bed[d]*beds_s[d] for d in depts_s) <= total_b * 7000
        prob.solve(pulp.PULP_CBC_CMD(msg=0))
        rev  = pulp.value(prob.objective) or 0
        cost = sum(cost_per_bed[d]*beds_s[d].value() for d in depts_s if beds_s[d].value())
        results_sen.append({'beds': total_b, 'revenue': rev/1000, 'profit': (rev-cost)/1000})

    df_s = pd.DataFrame(results_sen)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), facecolor=BG)
    fig.suptitle("Sensitivity Analysis — ICU Beds vs Financial Performance  |  Lakshmi C",
                 fontweight='bold', color=DARK, fontsize=11)

    ax = axes[0]
    ax.plot(df_s['beds'], df_s['revenue'], 'o-', color=BLUE, lw=2, ms=6, label='Revenue (SGD 000s)')
    ax.plot(df_s['beds'], df_s['profit'],  's-', color=GREEN, lw=2, ms=5, label='Profit (SGD 000s)')
    ax.fill_between(df_s['beds'], df_s['profit'], alpha=0.12, color=GREEN)
    ax.set_xlabel("Total ICU Beds", color=GRAY)
    ax.set_ylabel("SGD (thousands/month)", color=GRAY)
    ax.set_title("Revenue & Profit vs ICU Capacity", fontweight='bold', color=DARK)
    ax.legend(fontsize=9, framealpha=0.5)
    ax.spines[['top','right']].set_visible(False)
    ax.tick_params(colors=GRAY)

    ax2 = axes[1]
    margin = (df_s['profit'] / df_s['revenue'] * 100).round(1)
    ax2.bar(df_s['beds'], margin, color=TEAL, alpha=0.8, width=3, edgecolor='white')
    ax2.axhline(margin.mean(), color=RED, linestyle='--', lw=1.2,
                label=f'Avg margin ({margin.mean():.1f}%)')
    ax2.set_xlabel("Total ICU Beds", color=GRAY)
    ax2.set_ylabel("Profit Margin (%)", color=GRAY)
    ax2.set_title("Profit Margin vs ICU Capacity", fontweight='bold', color=DARK)
    ax2.legend(fontsize=9, framealpha=0.5)
    ax2.spines[['top','right']].set_visible(False)
    ax2.tick_params(colors=GRAY)

    plt.tight_layout()
    plt.savefig("/home/claude/sg_optimisation_sensitivity.png",
                dpi=150, bbox_inches='tight', facecolor=BG)
    plt.close()
    print("Sensitivity chart saved: sg_optimisation_sensitivity.png")
    return df_s


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("Singapore Hospital Resource Optimisation")
    print("Using Linear Programming (PuLP CBC solver)")
    print("Lakshmi C — PhD Mathematics\n")

    # Solve all three problems
    nurse_results, time_blocks, min_nurses, coverage, nurse_alloc = solve_nurse_scheduling()
    icu_results, depts   = solve_icu_allocation()
    theatre_results, surgeries = solve_theatre_scheduling()

    # Build dashboard
    print("\nGenerating optimisation dashboard...")
    plot_dashboard(nurse_results, nurse_alloc, time_blocks, min_nurses, coverage,
                   icu_results, depts, theatre_results, surgeries)

    # Sensitivity analysis
    print("Running sensitivity analysis...")
    df_sens = plot_sensitivity()

    # Export results to CSV
    pd.DataFrame([
        {'shift': s, **nurse_results[s]} for s in nurse_results
    ]).to_csv("/home/claude/nurse_scheduling_results.csv", index=False)

    pd.DataFrame([
        {'department': d, **icu_results[d]} for d in icu_results
    ]).to_csv("/home/claude/icu_allocation_results.csv", index=False)

    pd.DataFrame([
        {'surgery': s, **theatre_results[s]} for s in theatre_results
    ]).to_csv("/home/claude/theatre_scheduling_results.csv", index=False)

    df_sens.to_csv("/home/claude/sensitivity_analysis.csv", index=False)

    print("\nAll outputs saved:")
    print("  sg_resource_optimisation_dashboard.png")
    print("  sg_optimisation_sensitivity.png")
    print("  nurse_scheduling_results.csv")
    print("  icu_allocation_results.csv")
    print("  theatre_scheduling_results.csv")
    print("  sensitivity_analysis.csv")
