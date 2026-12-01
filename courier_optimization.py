"""
Courier Delivery Route Optimization - Transportation Problem (Linear Programming)
Course: MAT4002 - Introduction to Operations Research (Experiential Learning Mini Project)
Students: Nivedith P (20252MCA0058), Nakul Satheesh (20252MCA0057)
Presidency University, Bengaluru - School of Information Science

Methods Implemented:
1. North-West Corner Method (NWCM)
2. Least Cost Method (LCM)
3. Vogel's Approximation Method (VAM) with detailed step-by-step penalty logs
4. MODI Method (u-v method) for Optimality Verification & Opportunity Costs
5. Linear Programming Solver (SciPy linprog / HiGHS solver) with Dual Values
6. Sensitivity Analysis of Unused Routes & Break-Even Cost Analysis
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import linprog

# ----------------- Problem Setup -----------------
HUBS = ["H1 Yelahanka", "H2 Whitefield", "H3 Electronic City"]
ZONES = ["Z1 Indiranagar", "Z2 Koramangala", "Z3 Jayanagar", "Z4 Hebbal"]

# Unit delivery cost matrix (Rs. per parcel)
# Rows: Hubs (H1, H2, H3)
# Cols: Zones (Z1, Z2, Z3, Z4)
COST_MATRIX = np.array([
    [14.0, 18.0, 22.0,  8.0],  # H1 Yelahanka
    [ 9.0, 12.0, 20.0, 21.0],  # H2 Whitefield
    [20.0, 10.0, 11.0, 25.0]   # H3 Electronic City
], dtype=float)

# Hub supply (parcels available)
SUPPLY = [300.0, 400.0, 300.0]

# Zone demand (parcels required)
DEMAND = [250.0, 300.0, 250.0, 200.0]

def compute_total_cost(allocation, cost_matrix=COST_MATRIX):
    """Calculates total transportation cost sum(c_ij * x_ij)"""
    return float(np.sum(allocation * cost_matrix))

# ----------------- 1. North-West Corner Method -----------------
def north_west_corner(supply=SUPPLY, demand=DEMAND, cost_matrix=COST_MATRIX):
    s = list(supply)
    d = list(demand)
    m, n = len(s), len(d)
    X = np.zeros((m, n), dtype=float)
    i = 0
    j = 0
    steps = []
    
    while i < m and j < n:
        qty = min(s[i], d[j])
        X[i, j] = qty
        s[i] -= qty
        d[j] -= qty
        steps.append((i, j, qty, cost_matrix[i, j], qty * cost_matrix[i, j]))
        
        if s[i] == 0 and i < m - 1:
            i += 1
        else:
            j += 1
            
    return X, compute_total_cost(X, cost_matrix), steps

# ----------------- 2. Least Cost Method -----------------
def least_cost_method(supply=SUPPLY, demand=DEMAND, cost_matrix=COST_MATRIX):
    s = list(supply)
    d = list(demand)
    m, n = len(s), len(d)
    X = np.zeros((m, n), dtype=float)
    rows = set(range(m))
    cols = set(range(n))
    steps = []
    
    while rows and cols:
        # Find cell with minimum cost among active rows and cols
        min_cost, i, j = min((cost_matrix[r, c], r, c) for r in rows for c in cols)
        qty = min(s[i], d[j])
        X[i, j] = qty
        s[i] -= qty
        d[j] -= qty
        steps.append((i, j, qty, min_cost, qty * min_cost))
        
        if s[i] == 0:
            rows.discard(i)
        else:
            cols.discard(j)
            
    return X, compute_total_cost(X, cost_matrix), steps

# ----------------- 3. Vogel's Approximation Method (VAM) -----------------
def vogel_approximation_method(supply=SUPPLY, demand=DEMAND, cost_matrix=COST_MATRIX, hubs=None, zones=None, verbose=False):
    s = list(supply)
    d = list(demand)
    m, n = len(s), len(d)
    if hubs is None:
        hubs = [f"H{i+1}" for i in range(m)]
    if zones is None:
        zones = [f"Z{j+1}" for j in range(n)]
        
    X = np.zeros((m, n), dtype=float)
    rows = set(range(m))
    cols = set(range(n))
    iteration_logs = []
    
    it = 0
    while rows and cols:
        it += 1
        
        def penalty(arr):
            s_arr = sorted(arr)
            return float(s_arr[1] - s_arr[0]) if len(s_arr) > 1 else float(s_arr[0])
            
        row_penalties = {r: penalty([cost_matrix[r, c] for c in cols]) for r in rows}
        col_penalties = {c: penalty([cost_matrix[r, c] for r in rows]) for c in cols}
        
        max_row_pen = max(row_penalties.values()) if row_penalties else -1
        max_col_pen = max(col_penalties.values()) if col_penalties else -1
        max_penalty = max(max_row_pen, max_col_pen)
        
        candidates = []
        for r in rows:
            if row_penalties[r] == max_penalty:
                c_min = min(cols, key=lambda c: cost_matrix[r, c])
                candidates.append((cost_matrix[r, c_min], r, c_min, f"Row H{r+1}"))
        for c in cols:
            if col_penalties[c] == max_penalty:
                r_min = min(rows, key=lambda r: cost_matrix[r, c])
                candidates.append((cost_matrix[r_min, c], r_min, c, f"Col Z{c+1}"))
                
        # Pick the candidate cell with least cost
        min_cost, i, j, line_type = min(candidates, key=lambda item: (item[0], item[1], item[2]))
        qty = min(s[i], d[j])
        X[i, j] = qty
        s[i] -= qty
        d[j] -= qty
        
        h_name = hubs[i] if i < len(hubs) else f"H{i+1}"
        z_name = zones[j] if j < len(zones) else f"Z{j+1}"
        
        iteration_logs.append({
            "iter": it,
            "row_penalties": {f"H{r+1}": row_penalties[r] for r in sorted(rows)},
            "col_penalties": {f"Z{c+1}": col_penalties[c] for c in sorted(cols)},
            "max_penalty": max_penalty,
            "line": line_type,
            "allocated_cell": (i, j),
            "hub": h_name,
            "zone": z_name,
            "parcels": qty,
            "cost_per_parcel": cost_matrix[i, j],
            "subtotal": qty * cost_matrix[i, j]
        })
        
        if verbose:
            print(f"VAM Iteration {it}: Row Pen {row_penalties}, Col Pen {col_penalties} -> Allocated {qty} parcels to ({h_name}, {z_name})")
            
        if s[i] == 0:
            rows.discard(i)
        else:
            cols.discard(j)
            
    return X, compute_total_cost(X, cost_matrix), iteration_logs

# ----------------- 4. MODI (u-v) Method -----------------
def modi_optimality_test(allocation, cost_matrix=COST_MATRIX, hubs=None, zones=None):
    m, n = allocation.shape
    if hubs is None:
        hubs = [f"H{i+1}" for i in range(m)]
    if zones is None:
        zones = [f"Z{j+1}" for j in range(n)]
        
    basic_cells = [(i, j) for i in range(m) for j in range(n) if allocation[i, j] > 0]
    
    # Calculate u and v dual variables: u_i + v_j = c_ij for basic cells
    u = [None] * m
    v = [None] * n
    u[0] = 0.0  # reference convention
    
    # Iteratively resolve u and v
    while None in u or None in v:
        progress = False
        for i, j in basic_cells:
            if u[i] is not None and v[j] is None:
                v[j] = float(cost_matrix[i, j] - u[i])
                progress = True
            elif v[j] is not None and u[i] is None:
                u[i] = float(cost_matrix[i, j] - v[j])
                progress = True
        if not progress:
            # Handle any disconnected components by assigning 0.0 to first unassigned u
            for k in range(m):
                if u[k] is None:
                    u[k] = 0.0
                    progress = True
                    break
            if not progress:
                for l in range(n):
                    if v[l] is None:
                        v[l] = 0.0
                        break
                    
    # Compute opportunity cost Delta_ij = c_ij - u_i - v_j
    delta = np.zeros((m, n), dtype=float)
    for i in range(m):
        for j in range(n):
            delta[i, j] = cost_matrix[i, j] - u[i] - v[j]
            
    is_optimal = bool((delta >= -1e-7).all())
    is_unique = bool((delta[allocation == 0] > 1e-7).all())
    
    # Sensitivity analysis table for non-basic (unused) routes
    unused_sensitivity = []
    for i in range(m):
        for j in range(n):
            if allocation[i, j] == 0:
                opp_cost = delta[i, j]
                curr_cost = cost_matrix[i, j]
                breakeven = curr_cost - opp_cost
                h_name = hubs[i] if i < len(hubs) else f"H{i+1}"
                z_name = zones[j] if j < len(zones) else f"Z{j+1}"
                unused_sensitivity.append({
                    "route": f"{h_name} -> {z_name}",
                    "hub": h_name,
                    "zone": z_name,
                    "current_cost": curr_cost,
                    "opportunity_cost": opp_cost,
                    "break_even_cost": breakeven,
                    "pct_reduction_needed": (opp_cost / curr_cost * 100) if curr_cost > 0 else 0.0
                })
                
    return {
        "u": u,
        "v": v,
        "delta": delta,
        "is_optimal": is_optimal,
        "is_unique": is_unique,
        "unused_sensitivity": unused_sensitivity
    }

# ----------------- 5. LP Solver (SciPy linprog HiGHS) -----------------
def solve_lp(supply=SUPPLY, demand=DEMAND, cost_matrix=COST_MATRIX):
    m = len(supply)
    n = len(demand)
    c_flat = cost_matrix.flatten()
    
    A_eq = []
    b_eq = []
    
    # Supply constraints: sum_j x_ij = s_i
    for i in range(m):
        row = np.zeros(m * n)
        row[i * n : (i + 1) * n] = 1.0
        A_eq.append(row)
        b_eq.append(supply[i])
        
    # Demand constraints: sum_i x_ij = d_j
    for j in range(n):
        row = np.zeros(m * n)
        row[j::n] = 1.0
        A_eq.append(row)
        b_eq.append(demand[j])
        
    res = linprog(
        c_flat,
        A_eq=A_eq,
        b_eq=b_eq,
        bounds=(0, None),
        method="highs"
    )
    
    X_opt = res.x.reshape(m, n)
    optimal_cost = res.fun
    marginals = res.eqlin.marginals if hasattr(res, 'eqlin') and hasattr(res.eqlin, 'marginals') else None
    
    return {
        "success": res.success,
        "status_message": res.message,
        "optimal_cost": optimal_cost,
        "allocation": X_opt,
        "marginals": marginals
    }

# ----------------- Verification & Execution -----------------
if __name__ == "__main__":
    print("=" * 60)
    print("COURIER DELIVERY ROUTE OPTIMIZATION - EXECUTION")
    print("=" * 60)
    
    X_nwc, cost_nwc, _ = north_west_corner()
    X_lcm, cost_lcm, _ = least_cost_method()
    X_vam, cost_vam, vam_logs = vogel_approximation_method(verbose=False)
    
    print(f"1. North-West Corner Total Cost : Rs. {cost_nwc:,.2f}")
    print(f"2. Least Cost Method Total Cost : Rs. {cost_lcm:,.2f}")
    print(f"3. Vogel's (VAM) Total Cost     : Rs. {cost_vam:,.2f}")
    
    modi_res = modi_optimality_test(X_vam)
    print("\nMODI Optimality Test on VAM Solution:")
    print("  u values (Hub duals):", modi_res["u"])
    print("  v values (Zone duals):", modi_res["v"])
    print("  Is optimal?", modi_res["is_optimal"])
    print("  Is uniquely optimal?", modi_res["is_unique"])
    print("  Opportunity Costs (Delta = C - u - v):")
    print(np.round(modi_res["delta"], 2))
    
    lp_res = solve_lp()
    print(f"\nSciPy HiGHS LP Solver Status: {lp_res['status_message']}")
    print(f"Solver Optimal Cost: Rs. {lp_res['optimal_cost']:,.2f}")
    print("Allocations Match VAM?", np.allclose(X_vam, lp_res["allocation"]))
    
    print("\nOptimal Active Route Plan:")
    for i in range(len(HUBS)):
        for j in range(len(ZONES)):
            if lp_res["allocation"][i, j] > 1e-5:
                parcels = lp_res["allocation"][i, j]
                unit_c = COST_MATRIX[i, j]
                tot_c = parcels * unit_c
                print(f"  {HUBS[i]:20s} -> {ZONES[j]:16s} : {parcels:6.0f} parcels @ Rs.{unit_c:2.0f} = Rs.{tot_c:8,.0f}")
                
    print("=" * 60)
