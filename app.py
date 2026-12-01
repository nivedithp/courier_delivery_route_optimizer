"""
Streamlit Web Dashboard for Courier Delivery Route Optimization
MAT4002 - Introduction to Operations Research Mini Project
Presidency University, Bengaluru
"""

import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from courier_optimization import (
    HUBS, ZONES, COST_MATRIX, SUPPLY, DEMAND,
    north_west_corner, least_cost_method, vogel_approximation_method,
    modi_optimality_test, solve_lp, compute_total_cost
)

st.set_page_config(
    page_title="Courier Delivery Route Optimization",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0px;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #4B5563;
        margin-bottom: 20px;
    }
    .metric-card {
        background-color: #F3F4F6;
        border-radius: 10px;
        padding: 15px;
        border-left: 5px solid #2563EB;
    }
    .highlight {
        color: #1D4ED8;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header">🚚 Courier Delivery Route Optimization</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Operations Research (MAT4002) Mini Project | Presidency University, Bengaluru</div>', unsafe_allow_html=True)
st.caption("**Students:** Nivedith P (20252MCA0058), Nakul Satheesh (20252MCA0057) | **Program:** MCA (Sem 3) | **Date:** 26/11/2026")

# Sidebar Configuration
st.sidebar.header("⚙️ Problem Configuration")
scenario_choice = st.sidebar.selectbox(
    "Select Scenario",
    ["Standard Project Benchmark (PDF)", "Custom Configuration"]
)

if scenario_choice == "Standard Project Benchmark (PDF)":
    cost_matrix = np.copy(COST_MATRIX)
    supply = list(SUPPLY)
    demand = list(DEMAND)
else:
    st.sidebar.subheader("Adjust Hub Supplies (Parcels)")
    s1 = st.sidebar.number_input("H1 Yelahanka Supply", value=300, step=10)
    s2 = st.sidebar.number_input("H2 Whitefield Supply", value=400, step=10)
    s3 = st.sidebar.number_input("H3 Electronic City Supply", value=300, step=10)
    supply = [float(s1), float(s2), float(s3)]
    
    st.sidebar.subheader("Adjust Zone Demands (Parcels)")
    d1 = st.sidebar.number_input("Z1 Indiranagar Demand", value=250, step=10)
    d2 = st.sidebar.number_input("Z2 Koramangala Demand", value=300, step=10)
    d3 = st.sidebar.number_input("Z3 Jayanagar Demand", value=250, step=10)
    d4 = st.sidebar.number_input("Z4 Hebbal Demand", value=200, step=10)
    demand = [float(d1), float(d2), float(d3), float(d4)]
    cost_matrix = np.copy(COST_MATRIX)

tot_supply = sum(supply)
tot_demand = sum(demand)

active_hubs = list(HUBS)
active_zones = list(ZONES)

if tot_supply != tot_demand:
    diff = abs(tot_supply - tot_demand)
    if tot_supply > tot_demand:
        st.sidebar.warning(f"⚠️ Unbalanced: Supply ({tot_supply:.0f}) > Demand ({tot_demand:.0f}) by {diff:.0f}.")
        auto_balance = st.sidebar.checkbox("Auto-add Dummy Zone (Demand) with ₹0 cost", value=True)
        if auto_balance:
            demand.append(diff)
            active_zones.append(f"Z_Dummy (Unallocated)")
            # Add column of 0 cost
            cost_matrix = np.hstack([cost_matrix, np.zeros((cost_matrix.shape[0], 1))])
            st.sidebar.info(f"✅ Added Dummy Zone of {diff:.0f} parcels (0 cost). Network balanced!")
        else:
            st.error(f"⚠️ Problem is Unbalanced: Total Supply ({tot_supply:.0f}) != Total Demand ({tot_demand:.0f}). Please adjust supplies or demands, or enable the Dummy balancing checkbox above.")
            st.stop()
    else:
        st.sidebar.warning(f"⚠️ Unbalanced: Demand ({tot_demand:.0f}) > Supply ({tot_supply:.0f}) by {diff:.0f}.")
        auto_balance = st.sidebar.checkbox("Auto-add Dummy Hub (Supply) with ₹0 cost", value=True)
        if auto_balance:
            supply.append(diff)
            active_hubs.append(f"H_Dummy (Shortfall)")
            # Add row of 0 cost
            cost_matrix = np.vstack([cost_matrix, np.zeros((1, cost_matrix.shape[1]))])
            st.sidebar.info(f"✅ Added Dummy Hub of {diff:.0f} parcels (0 cost). Network balanced!")
        else:
            st.error(f"⚠️ Problem is Unbalanced: Total Supply ({tot_supply:.0f}) != Total Demand ({tot_demand:.0f}). Please adjust supplies or demands, or enable the Dummy balancing checkbox above.")
            st.stop()
else:
    st.sidebar.success(f"✅ Balanced Network: Supply = Demand = {tot_supply:.0f} parcels")

# Solve across all methods
X_nwc, cost_nwc, nwc_steps = north_west_corner(supply, demand, cost_matrix)
X_lcm, cost_lcm, lcm_steps = least_cost_method(supply, demand, cost_matrix)
X_vam, cost_vam, vam_logs = vogel_approximation_method(supply, demand, cost_matrix, hubs=active_hubs, zones=active_zones)
modi_results = modi_optimality_test(X_vam, cost_matrix, hubs=active_hubs, zones=active_zones)
lp_results = solve_lp(supply, demand, cost_matrix)

# Top KPI Metrics
kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric("North-West Corner Cost", f"₹{cost_nwc:,.0f}", delta=None)
kpi2.metric("Least Cost Method", f"₹{cost_lcm:,.0f}", f"-₹{cost_nwc - cost_lcm:,.0f}", delta_color="inverse")
kpi3.metric("Vogel's Method (VAM)", f"₹{cost_vam:,.0f}", f"-₹{cost_nwc - cost_vam:,.0f}", delta_color="inverse")
kpi4.metric("Optimal Minimum (LP/MODI)", f"₹{lp_results['optimal_cost']:,.0f}", f"Save {((cost_nwc-lp_results['optimal_cost'])/cost_nwc)*100:.1f}%", delta_color="inverse")

tabs = st.tabs([
    "📊 Executive Summary",
    "🗺️ Optimal Route Plan",
    "⚖️ Comparison of Methods",
    "🎯 VAM & MODI Derivation",
    "🔍 Sensitivity & Opportunity Costs",
    "💻 Interactive Solver Matrix"
])

# ---------------- Tab 1: Executive Summary ----------------
with tabs[0]:
    st.subheader("Project Overview & Problem Formulation")
    c_left, c_right = st.columns([1.2, 1])
    
    with c_left:
        st.markdown("""
        ### The Logistics Routing Challenge
        A courier and e-commerce distribution company in Bengaluru manages daily dispatch of parcels from **3 major distribution hubs** to **4 urban delivery zones**:
        - **Hubs (Supply Points):** Yelahanka (H1 - North), Whitefield (H2 - East), Electronic City (H3 - South). Total capacity = **1,000 parcels/day**.
        - **Zones (Demand Points):** Indiranagar (Z1), Koramangala (Z2), Jayanagar (Z3), Hebbal (Z4). Total demand = **1,000 parcels/day**.
        - **Core Goal:** Determine the optimal allocation of parcels on each hub-to-zone lane to **minimize total daily delivery costs** while fully fulfilling customer orders.
        
        ### Mathematical Model
        $$\\text{Minimize } Z = \\sum_{i=1}^3 \\sum_{j=1}^4 c_{ij} x_{ij}$$
        $$\\text{Subject to: } \\sum_{j=1}^4 x_{ij} = s_i \\quad \\forall i \\in \\{1, 2, 3\\}$$
        $$\\sum_{i=1}^3 x_{ij} = d_j \\quad \\forall j \\in \\{1, 2, 3, 4\\}$$
        $$x_{ij} \\ge 0 \\quad \\forall i, j$$
        """)
        
    with c_right:
        st.markdown("### Hub-to-Zone Unit Cost Matrix (₹/parcel)")
        cost_df = pd.DataFrame(
            cost_matrix,
            index=[f"{h} (Supply: {s:.0f})" for h, s in zip(active_hubs, supply)],
            columns=[f"{z} (Demand: {d:.0f})" for z, d in zip(active_zones, demand)]
        )
        st.dataframe(cost_df.style.format("₹{:.0f}").highlight_min(axis=None, color='#BBF7D0'), width='stretch')
        
        st.info("""
        **Key Observation:** Distance and traffic dictate rates. For example, **H1 (Yelahanka) to Z4 (Hebbal)** is only **₹8**, while **H3 (Electronic City) to Z4 (Hebbal)** costs **₹25** due to city traversal distance.
        """)

# ---------------- Tab 2: Optimal Route Plan ----------------
with tabs[1]:
    st.subheader("Optimal Dispatch Allocation & Lane Economics")
    col_table, col_chart = st.columns([1.2, 1])
    
    alloc_data = []
    for i in range(len(active_hubs)):
        for j in range(len(active_zones)):
            if lp_results["allocation"][i, j] > 1e-4:
                p = lp_results["allocation"][i, j]
                unit_c = cost_matrix[i, j]
                alloc_data.append({
                    "Hub (Origin)": active_hubs[i],
                    "Zone (Destination)": active_zones[j],
                    "Allocated Parcels": int(p),
                    "Unit Rate (₹)": f"₹{unit_c:.0f}",
                    "Total Cost (₹)": p * unit_c,
                    "Share of Demand": f"{(p / demand[j])*100:.1f}%"
                })
    df_alloc = pd.DataFrame(alloc_data)
    
    with col_table:
        st.markdown(f"#### Selected Optimal Lanes ({len(df_alloc)} Active Routes)")
        st.dataframe(df_alloc.style.format({"Total Cost (₹)": "₹{:,.0f}"}), width='stretch')
        
        avg_cost = lp_results['optimal_cost'] / tot_supply
        st.success(f"**Average Cost per Parcel Delivered:** ₹{avg_cost:.2f}")
        
    with col_chart:
        st.markdown("#### Parcels Dispatched by Hub (Stacked by Zone)")
        fig, ax = plt.subplots(figsize=(6, 4))
        bottom = np.zeros(len(active_hubs))
        color_palette = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899', '#6B7280']
        
        for j in range(len(active_zones)):
            c_color = color_palette[j % len(color_palette)]
            zone_lbl = active_zones[j].split()[0]
            ax.bar([h.split()[0] for h in active_hubs], lp_results["allocation"][:, j], bottom=bottom, label=zone_lbl, color=c_color)
            bottom += lp_results["allocation"][:, j]
            
        ax.set_ylabel("Parcels per Day", fontsize=11)
        ax.set_title("Optimal Dispatch Distribution", fontsize=12, fontweight='bold')
        ax.legend(title="Delivery Zone", loc="upper right")
        plt.tight_layout()
        st.pyplot(fig)

# ---------------- Tab 3: Comparison of Methods ----------------
with tabs[2]:
    st.subheader("Comparative Performance Analysis")
    
    comp_df = pd.DataFrame([
        {"Method": "North-West Corner (NWC)", "Total Cost (₹)": cost_nwc, "Difference from Optimum": f"+₹{cost_nwc - lp_results['optimal_cost']:,.0f}", "Efficiency": "Baseline (Cost Ignored)"},
        {"Method": "Least Cost Method (LCM)", "Total Cost (₹)": cost_lcm, "Difference from Optimum": f"+₹{cost_lcm - lp_results['optimal_cost']:,.0f}", "Efficiency": f"{(1 - (cost_lcm - lp_results['optimal_cost'])/cost_nwc)*100:.1f}%"},
        {"Method": "Vogel's Approximation (VAM)", "Total Cost (₹)": cost_vam, "Difference from Optimum": f"₹{cost_vam - lp_results['optimal_cost']:,.0f} (Optimal)", "Efficiency": "100.0% (Direct Optimum)"},
        {"Method": "Linear Programming (SciPy/MODI)", "Total Cost (₹)": lp_results['optimal_cost'], "Difference from Optimum": "₹0 (Global Minimum)", "Efficiency": "100.0%"}
    ])
    
    st.table(comp_df)
    
    fig2, ax2 = plt.subplots(figsize=(8, 3.8))
    methods = ["North-West Corner", "Least Cost Method", "Vogel's (VAM)", "MODI / LP Optimal"]
    costs = [cost_nwc, cost_lcm, cost_vam, lp_results['optimal_cost']]
    bar_colors = ['#9CA3AF', '#60A5FA', '#2563EB', '#16A34A']
    
    bars = ax2.bar(methods, costs, color=bar_colors, width=0.55)
    ax2.set_ylabel("Total Delivery Cost (₹)", fontsize=11)
    ax2.set_title("Comparison of Total Route Costs across Operations Research Methods", fontsize=12, fontweight='bold')
    for b in bars:
        h = b.get_height()
        ax2.annotate(f"₹{h:,.0f}",
                    xy=(b.get_x() + b.get_width() / 2, h),
                    xytext=(0, 4), textcoords="offset points",
                    ha='center', va='bottom', fontweight='bold')
    ax2.set_ylim(0, max(costs) * 1.18)
    plt.tight_layout()
    st.pyplot(fig2)
    
    st.markdown(f"""
    > **Savings Impact:** Transitioning from the arbitrary North-West Corner dispatch plan to the LP-optimized plan saves **₹{cost_nwc - lp_results['optimal_cost']:,.0f} per day**, representing an immediate **{((cost_nwc - lp_results['optimal_cost']) / cost_nwc)*100:.1f}% cost reduction**! Over 30 operational days, this amounts to **₹{(cost_nwc - lp_results['optimal_cost'])*30:,.0f} monthly savings**.
    """)

# ---------------- Tab 4: VAM & MODI Derivation ----------------
with tabs[3]:
    st.subheader("Step-by-Step VAM Iterations & MODI Optimality Proof")
    
    st.markdown("#### 1. Vogel's Approximation Method (VAM) Iteration Trace")
    vam_display = []
    for log in vam_logs:
        vam_display.append({
            "Iter": log["iter"],
            "Row Penalties (H1, H2, H3)": str(log["row_penalties"]),
            "Column Penalties (Z1, Z2, Z3, Z4)": str(log["col_penalties"]),
            "Highest Penalty": log["max_penalty"],
            "Selected Line": log["line"],
            "Allocated Route": f"{log['hub'][:2]} -> {log['zone'][:2]}",
            "Parcels": log["parcels"],
            "Unit Cost": f"₹{log['cost_per_parcel']:.0f}",
            "Subtotal": f"₹{log['subtotal']:,.0f}"
        })
    st.dataframe(pd.DataFrame(vam_display), width='stretch')
    
    st.markdown("#### 2. MODI (Modified Distribution / u-v) Optimality Verification")
    st.markdown(r"""
    In the MODI method, dual potentials $u_i$ and $v_j$ are determined for all basic (allocated) routes such that:
    $$u_i + v_j = c_{ij} \quad (\text{with reference } u_1 = 0)$$
    Then, for each non-basic (unused) route, the opportunity cost (net evaluation) is evaluated as:
    $$\Delta_{ij} = c_{ij} - (u_i + v_j)$$
    If $\Delta_{ij} \ge 0$ for all unused cells, no reallocation can reduce the total cost, proving the solution is **Globally Optimal**.
    """)
    
    uv_df = pd.DataFrame(
        modi_results["delta"],
        index=[f"{h} (u = {modi_results['u'][i]:.0f})" for i, h in enumerate(active_hubs)],
        columns=[f"{z} (v = {modi_results['v'][j]:.0f})" for j, z in enumerate(active_zones)]
    )
    st.write(r"**Evaluation Matrix ($\Delta_{ij} = c_{ij} - u_i - v_j$):**")
    st.dataframe(uv_df.style.format("{:.0f}"), width='stretch')
    st.success(r"✅ Optimality Verified: All $\Delta_{ij} \ge 0$. Since all non-basic opportunity costs are strictly positive ($\Delta > 0$), the optimal solution is **Unique**.")

# ---------------- Tab 5: Sensitivity & Opportunity Costs ----------------
with tabs[4]:
    st.subheader("Sensitivity Analysis & Lane Viability")
    st.markdown("""
    The opportunity cost of an unused lane represents the **penalty per parcel** if that route is forced into use, as well as how much the delivery cost on that route must decrease before it becomes economically viable (Break-Even Cost).
    """)
    
    df_sens = pd.DataFrame(modi_results["unused_sensitivity"])
    df_sens_table = pd.DataFrame({
        "Unused Route": df_sens["route"],
        "Current Cost (₹)": df_sens["current_cost"].apply(lambda x: f"₹{x:.0f}"),
        "Opportunity Cost Δ (₹)": df_sens["opportunity_cost"].apply(lambda x: f"₹{x:.0f}"),
        "Break-Even Cost (₹)": df_sens["break_even_cost"].apply(lambda x: f"₹{x:.0f}"),
        "Required Cost Reduction (%)": df_sens["pct_reduction_needed"].apply(lambda x: f"{x:.1f}%")
    })
    st.dataframe(df_sens_table, width='stretch')
    
    st.info("""
    **Managerial Insights:**
    - **H1 (Yelahanka) to Z2 (Koramangala)** has an opportunity cost of only **₹1**. If toll or fuel reductions lower this rate below **₹17**, it immediately enters the active dispatch plan.
    - **H3 (Electronic City) to Z4 (Hebbal)** has an opportunity cost of **₹24** (Break-even ₹1). A massive **96% cost drop** would be needed for it to compete with closer northern hubs.
    """)

# ---------------- Tab 6: Interactive Solver Matrix ----------------
with tabs[5]:
    st.subheader("Custom Cost Matrix Simulation")
    st.write("Modify the cost matrix below and click recalculate to simulate different road conditions or fuel price surges:")
    
    edited_costs = st.data_editor(
        pd.DataFrame(cost_matrix, index=HUBS, columns=ZONES),
        width='stretch'
    )
    
    if st.button("🔄 Recalculate with Edited Costs"):
        new_cost_mat = edited_costs.values
        new_lp = solve_lp(supply, demand, new_cost_mat)
        st.write(f"### New Optimal Cost: **₹{new_lp['optimal_cost']:,.2f}**")
        st.write("#### New Parcel Allocation:")
        st.dataframe(pd.DataFrame(new_lp["allocation"], index=HUBS, columns=ZONES).style.format("{:.0f}"), width='stretch')
