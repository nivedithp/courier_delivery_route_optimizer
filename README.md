# Courier Delivery Route Optimization using the Transportation Problem (Linear Programming)

**Course:** MAT4002 - Introduction to Operations Research  
**Academic Year:** 2026–27 | **Program:** Master of Computer Applications (MCA - Sem 03)  
**Institution:** School of Information Science, Department of Mathematics, Presidency University, Bengaluru  
**Authors:**
- **Nivedith P** (Reg No: `20252MCA0058`)
- **Nakul Satheesh** (Reg No: `20252MCA0057`)

---

## 📌 Project Overview
This project formulates and solves a real-world courier last-mile hub-to-zone allocation problem using **Linear Programming (Transportation Problem)**.

Courier companies in metropolitan areas like Bengaluru face complex logistics decisions every morning: allocating parcels stored across distribution hubs to city delivery zones at minimum transport cost while meeting strict customer demands.

### Key Highlights:
- **3 Courier Hubs (Supply Points):** H1 Yelahanka (300 parcels), H2 Whitefield (400 parcels), H3 Electronic City (300 parcels) — **Total Supply: 1,000 parcels**.
- **4 Delivery Zones (Demand Points):** Z1 Indiranagar (250 parcels), Z2 Koramangala (300 parcels), Z3 Jayanagar (250 parcels), Z4 Hebbal (200 parcels) — **Total Demand: 1,000 parcels**.
- **12 Candidate Routes** evaluated with empirical distance/traffic-weighted unit costs (₹/parcel).
- **Methods Compared:**
  1. North-West Corner Method (NWCM) → **₹16,500**
  2. Least Cost Method (LCM) → **₹12,050**
  3. Vogel's Approximation Method (VAM) → **₹10,600**
  4. MODI (u-v) Method & SciPy `linprog` (HiGHS LP Solver) → **₹10,600 (Global Minimum)**
- **Economic Impact:** Saves **₹5,900/day (35.8%)** compared to arbitrary North-West Corner routing, amounting to **₹1,77,000/month** in direct fuel and operational savings.

---

## 🗂️ Project Structure

```
MATHSA/
├── Courier_Delivery_Route_Optimization_Report.pdf   # Complete 29-page official academic report
├── Courier_Delivery_Route_Optimization_Report.docx  # Word document format
├── courier_optimization.py                          # Core OR solver algorithms & verification engine
├── app.py                                           # Interactive Streamlit Web Application Dashboard
├── generate_charts.py                               # Script producing publication-grade charts
├── figure_5_1_optimal_routes.png                    # Optimal network routing diagram
├── figure_5_2_cost_comparison.png                   # OR methods cost comparison bar chart
├── figure_5_3_hub_dispatch.png                      # Optimal hub dispatch stacked bar chart
├── optimal_dispatch.png                             # Optimal dispatch chart (report match)
├── presentation_slides.html                         # Interactive 10-slide presentation deck
└── README.md                                        # Complete project documentation
```

---

## 🚀 How to Run the Project

### 1. Run the Python Optimization Solver
To execute the algorithmic comparison, VAM iteration trace, MODI opportunity costs, and SciPy HiGHS LP verification:

```bash
python courier_optimization.py
```

### 2. Launch the Interactive Web Dashboard
An interactive UI built with **Streamlit** allows you to visualize route allocations, compare methods, view step-by-step VAM/MODI logs, run sensitivity tests, and simulate custom cost or demand scenarios:

```bash
streamlit run app.py
```
*(The dashboard will launch locally at `http://localhost:8501`)*

### 3. Generate High-Resolution Figures
To regenerate all figures:
```bash
python generate_charts.py
```

### 4. View Presentation Slides
Open `presentation_slides.html` in any web browser to present the project slides for viva-voce and evaluations.

---

## 📐 Mathematical Formulation

### 1. Objective Function
Minimize total delivery cost:
$$\text{Minimize } Z = \sum_{i=1}^{3} \sum_{j=1}^{4} c_{ij} x_{ij}$$
$$\begin{aligned}
Z = 14x_{11} + 18x_{12} + 22x_{13} + 8x_{14} + 9x_{21} + 12x_{22} + 20x_{23} + 21x_{24} \\
+ 20x_{31} + 10x_{32} + 11x_{33} + 25x_{34}
\end{aligned}$$

### 2. Supply Constraints (Hub Dispatches)
$$x_{11} + x_{12} + x_{13} + x_{14} = 300 \quad \text{(H1 Yelahanka)}$$
$$x_{21} + x_{22} + x_{23} + x_{24} = 400 \quad \text{(H2 Whitefield)}$$
$$x_{31} + x_{32} + x_{33} + x_{34} = 300 \quad \text{(H3 Electronic City)}$$

### 3. Demand Constraints (Zone Requirements)
$$x_{11} + x_{21} + x_{31} = 250 \quad \text{(Z1 Indiranagar)}$$
$$x_{12} + x_{22} + x_{32} = 300 \quad \text{(Z2 Koramangala)}$$
$$x_{13} + x_{23} + x_{33} = 250 \quad \text{(Z3 Jayanagar)}$$
$$x_{14} + x_{24} + x_{34} = 200 \quad \text{(Z4 Hebbal)}$$

### 4. Non-negativity Constraints
$$x_{ij} \ge 0 \quad \forall i \in \{1, 2, 3\}, j \in \{1, 2, 3, 4\}$$

---

## 🏆 Final Optimal Route Plan

| Route (Hub $\to$ Zone) | Allocated Parcels | Unit Rate (₹/parcel) | Total Cost (₹) |
|---|:---:|:---:|:---:|
| **H1 Yelahanka $\to$ Z1 Indiranagar** | 100 | ₹14 | ₹1,400 |
| **H1 Yelahanka $\to$ Z4 Hebbal** | 200 | ₹8 | ₹1,600 |
| **H2 Whitefield $\to$ Z1 Indiranagar** | 150 | ₹9 | ₹1,350 |
| **H2 Whitefield $\to$ Z2 Koramangala** | 250 | ₹12 | ₹3,000 |
| **H3 Electronic City $\to$ Z2 Koramangala** | 50 | ₹10 | ₹500 |
| **H3 Electronic City $\to$ Z3 Jayanagar** | 250 | ₹11 | ₹2,750 |
| **Total** | **1,000** | **₹10.60 avg** | **₹10,600** |

---

## 🎯 Sensitivity Analysis of Unused Routes

The opportunity cost $\Delta_{ij} = c_{ij} - u_i - v_j$ shows how much total cost increases per parcel if an unallocated lane is forced into use:

| Unused Route | Current Cost (₹) | Opportunity Cost $\Delta_{ij}$ (₹) | Break-Even Cost (₹) | Required Cost Reduction |
|---|:---:|:---:|:---:|:---:|
| **H1 to Z2 (Koramangala)** | 18 | 1 | 17 | 5.6% |
| **H1 to Z3 (Jayanagar)** | 22 | 4 | 18 | 18.2% |
| **H2 to Z3 (Jayanagar)** | 20 | 7 | 13 | 35.0% |
| **H2 to Z4 (Hebbal)** | 21 | 18 | 3 | 85.7% |
| **H3 to Z1 (Indiranagar)** | 20 | 13 | 7 | 65.0% |
| **H3 to Z4 (Hebbal)** | 25 | 24 | 1 | 96.0% |

**Key Takeaways:**
- **Route H1 $\to$ Z2** is the closest alternative. A drop of only ₹2 in transport cost makes it viable.
- Since all $\Delta_{ij} > 0$ for non-basic variables, the optimal solution is **globally unique**.

---

## 🌍 Sustainable Development Goal (SDG) Alignment
- **SDG 9 (Industry, Innovation & Infrastructure):** Optimization of delivery networks through mathematical modeling.
- **SDG 11 (Sustainable Cities & Communities):** Rationalized last-mile dispatch routing decreases urban congestion in Bengaluru.
- **SDG 12 (Responsible Consumption & Production):** Minimized vehicle distance reduces wasted fuel and empty return trips.
- **SDG 13 (Climate Action):** Direct reduction in carbon emissions ($CO_2$) by cutting superfluous logistics transit mileage.
