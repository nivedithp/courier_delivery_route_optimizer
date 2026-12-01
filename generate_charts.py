"""
Generates high-resolution figures matching Figures 5.1, 5.2, 5.3 in the report.
"""
import numpy as np
import matplotlib.pyplot as plt

HUBS = ["H1 Yelahanka", "H2 Whitefield", "H3 Electronic City"]
ZONES = ["Z1 Indiranagar", "Z2 Koramangala", "Z3 Jayanagar", "Z4 Hebbal"]

# 1. Figure 5.2 - Total cost by solution method
fig, ax = plt.subplots(figsize=(8, 5), dpi=300)
methods = ["North-West\nCorner", "Least Cost\nMethod", "Vogel's (VAM)", "Optimal\n(MODI / linprog)"]
costs = [16500, 12050, 10600, 10600]
colors = ['#718096', '#4A5568', '#2B6CB0', '#2F855A']

bars = ax.bar(methods, costs, color=colors, width=0.52, edgecolor='black', linewidth=0.8)
ax.set_ylabel("Total daily delivery cost (Rs.)", fontsize=12, fontweight='bold')
ax.set_title("Total cost by solution method", fontsize=14, fontweight='bold', pad=15)
ax.set_ylim(0, 18500)
ax.grid(axis='y', linestyle='--', alpha=0.5)

for bar in bars:
    yval = bar.get_height()
    ax.text(bar.get_x() + bar.get_width() / 2, yval + 300, f"Rs. {yval:,.0f}",
            ha='center', va='bottom', fontsize=11, fontweight='bold')

plt.tight_layout()
plt.savefig("figure_5_2_cost_comparison.png", dpi=300)
plt.close()
print("Saved figure_5_2_cost_comparison.png")

# 2. Figure 5.3 - Parcels dispatched from each hub
fig, ax = plt.subplots(figsize=(8, 5.5), dpi=300)
hub_labels = ["H1 Yelahanka", "H2 Whitefield", "H3 Electronic City"]

# Allocations:
# H1: Z1=100, Z4=200
# H2: Z1=150, Z2=250
# H3: Z2=50, Z3=250
alloc_z1 = [100, 150, 0]
alloc_z2 = [0, 250, 50]
alloc_z3 = [0, 0, 250]
alloc_z4 = [200, 0, 0]

colors = ['#1E3A8A', '#2563EB', '#F59E0B', '#10B981']

p1 = ax.bar(hub_labels, alloc_z1, label="Z1 Indiranagar", color='#1E3A8A', width=0.45, edgecolor='black', linewidth=0.8)
p2 = ax.bar(hub_labels, alloc_z2, bottom=alloc_z1, label="Z2 Koramangala", color='#3B82F6', width=0.45, edgecolor='black', linewidth=0.8)
b3 = [a + b for a, b in zip(alloc_z1, alloc_z2)]
p3 = ax.bar(hub_labels, alloc_z3, bottom=b3, label="Z3 Jayanagar", color='#F59E0B', width=0.45, edgecolor='black', linewidth=0.8)
b4 = [a + b for a, b in zip(b3, alloc_z3)]
p4 = ax.bar(hub_labels, alloc_z4, bottom=b4, label="Z4 Hebbal", color='#10B981', width=0.45, edgecolor='black', linewidth=0.8)

# Add text annotations inside bars
# H1: 100 at y=50, 200 at y=200
ax.text(0, 50, "100", ha='center', va='center', color='white', fontweight='bold', fontsize=11)
ax.text(0, 200, "200", ha='center', va='center', color='white', fontweight='bold', fontsize=11)

# H2: 150 at y=75, 250 at y=275
ax.text(1, 75, "150", ha='center', va='center', color='white', fontweight='bold', fontsize=11)
ax.text(1, 275, "250", ha='center', va='center', color='white', fontweight='bold', fontsize=11)

# H3: 50 at y=25, 250 at y=175
ax.text(2, 25, "50", ha='center', va='center', color='white', fontweight='bold', fontsize=11)
ax.text(2, 175, "250", ha='center', va='center', color='white', fontweight='bold', fontsize=11)

ax.set_ylabel("Parcels dispatched per day", fontsize=12, fontweight='bold')
ax.set_title("Parcels dispatched from each hub at the optimum", fontsize=14, fontweight='bold', pad=15)
ax.set_ylim(0, 460)
ax.grid(axis='y', linestyle='--', alpha=0.5)
ax.legend(loc='upper right', framealpha=0.9)

plt.tight_layout()
plt.savefig("figure_5_3_hub_dispatch.png", dpi=300)
plt.savefig("optimal_dispatch.png", dpi=300)
plt.close()
print("Saved figure_5_3_hub_dispatch.png and optimal_dispatch.png")

# 3. Figure 5.1 & 4.1 Route Network Diagram
fig, ax = plt.subplots(figsize=(10, 6), dpi=300)

hub_coords = {"H1 Yelahanka\n(Supply: 300)": (0.1, 0.8), "H2 Whitefield\n(Supply: 400)": (0.1, 0.5), "H3 Electronic City\n(Supply: 300)": (0.1, 0.2)}
zone_coords = {"Z1 Indiranagar\n(Demand: 250)": (0.9, 0.85), "Z2 Koramangala\n(Demand: 300)": (0.9, 0.62), "Z3 Jayanagar\n(Demand: 250)": (0.9, 0.38), "Z4 Hebbal\n(Demand: 200)": (0.9, 0.15)}

# Draw hubs
for name, (x, y) in hub_coords.items():
    ax.scatter(x, y, s=2600, color='#1E3A8A', zorder=5)
    ax.text(x, y, name, color='white', ha='center', va='center', fontsize=9, fontweight='bold')

# Draw zones
for name, (x, y) in zone_coords.items():
    ax.scatter(x, y, s=2600, color='#047857', zorder=5)
    ax.text(x, y, name, color='white', ha='center', va='center', fontsize=9, fontweight='bold')

# Draw optimal routes
routes = [
    ("H1 Yelahanka\n(Supply: 300)", "Z1 Indiranagar\n(Demand: 250)", 100, 14),
    ("H1 Yelahanka\n(Supply: 300)", "Z4 Hebbal\n(Demand: 200)", 200, 8),
    ("H2 Whitefield\n(Supply: 400)", "Z1 Indiranagar\n(Demand: 250)", 150, 9),
    ("H2 Whitefield\n(Supply: 400)", "Z2 Koramangala\n(Demand: 300)", 250, 12),
    ("H3 Electronic City\n(Supply: 300)", "Z2 Koramangala\n(Demand: 300)", 50, 10),
    ("H3 Electronic City\n(Supply: 300)", "Z3 Jayanagar\n(Demand: 250)", 250, 11),
]

for h_name, z_name, parcels, rate in routes:
    x1, y1 = hub_coords[h_name]
    x2, y2 = zone_coords[z_name]
    ax.annotate("", xy=(x2 - 0.05, y2), xytext=(x1 + 0.05, y1),
                arrowprops=dict(arrowstyle="->", color='#2563EB', lw=2.5, mutation_scale=15))
    mid_x = (x1 + x2) / 2
    mid_y = (y1 + y2) / 2
    ax.text(mid_x, mid_y, f"{parcels} parcels\n(Rs.{rate})",
            bbox=dict(boxstyle="round,pad=0.3", fc="#FEF3C7", ec="#F59E0B", lw=1.2),
            ha='center', va='center', fontsize=8, fontweight='bold')

ax.set_xlim(-0.05, 1.05)
ax.set_ylim(0.05, 0.98)
ax.axis('off')
ax.set_title("Figure 5.1 - Optimal Route Plan and Parcels Dispatched per Lane", fontsize=14, fontweight='bold', pad=15)

plt.tight_layout()
plt.savefig("figure_5_1_optimal_routes.png", dpi=300)
plt.close()
print("Saved figure_5_1_optimal_routes.png")
