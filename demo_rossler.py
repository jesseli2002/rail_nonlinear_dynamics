"""
Period-doubling cascade to chaos in the Rössler system:

    p' = -q - r
    q' = p + a*q
    r' = b + r*(p - c)

b=2.0 and c=4.0 are fixed. The bifurcation parameter is a.

The inner fixed point F- undergoes a supercritical Hopf bifurcation at
a ≈ 0.125 (verified analytically — the complex conjugate eigenvalue pair
crosses the imaginary axis there with nonzero speed). For a > 0.125 a
stable limit cycle exists, and the period-doubling cascade to chaos
unfolds for a ∈ [0.126, 0.43].

AUTO strategy
-------------
1. Start at a=0.10, where F- is a stable spiral (below the Hopf).
2. Continue the equilibrium branch in a, detecting the Hopf point (HB1).
3. Branch-switch from HB1 onto the period-1 limit cycle branch (IPS=2, ISW=-1).
4. Continue the period-1 branch, detecting period-doubling points (PD).
5. Branch-switch from PD1 onto the period-2 branch.
6. Branch-switch from PD1 on the period-2 branch onto the period-4 branch.

Note on variable naming
-----------------------
PyCoBi reserves 'y' internally, so we use p, q, r instead of x, y, z.
"""

from pycobi import ODESystem
import matplotlib.pyplot as plt
import numpy as np

from dumb_dir_listing import AUTO_DIR
from pathlib import Path

# ============================================================
# Step 1: Paths and model loading
# ============================================================

PROJECT_DIR = Path(__file__).parent.resolve()

working_dir = PROJECT_DIR / "working_dir"
yaml_path = str(PROJECT_DIR) + "/demo_rossler/RosslerCircuit"

# Start at a=0.07, which is below the Hopf (a≈0.125).
# The fixed point F- at these parameters:
A0, B, C = 0.07, 2.0, 4.0
disc = C**2 - 4 * A0 * B
p_eq = float((C - np.sqrt(disc)) / 2)
q_eq = -p_eq / A0
r_eq = p_eq / A0
print(f"Starting equilibrium: p={p_eq:.4f}, q={q_eq:.4f}, r={r_eq:.4f}")

MAX_A = 0.42  # don't bother searching past this, it's chaos already
ode = ODESystem.from_yaml(
    str(yaml_path),
    auto_dir=AUTO_DIR,
    working_dir=str(working_dir),
    node_vars={
        "ros/RosslerOperator/p": p_eq,
        "ros/RosslerOperator/q": q_eq,
        "ros/RosslerOperator/r": r_eq,
        "ros/RosslerOperator/a": A0,
        "ros/RosslerOperator/b": B,
        "ros/RosslerOperator/c": C,
    },
    NMX=2000,
    NPR=5,
)

print("\033[32m ======== STARTING STEP 2============= \033[0m")

# ============================================================
# Step 2: Continue the equilibrium branch in a, find Hopf
# ============================================================

eq_sols, eq_cont = ode.run(
    origin=0,
    starting_point="EP",
    name="eq_branch",
    bidirectional=True,
    ICP="ros/RosslerOperator/a",
    RL0=0.0,
    RL1=MAX_A,
    IPS=1,
    ISP=2,
    ISW=1,
    NMX=8000,
    DS=1e-3,
    DSMIN=1e-7,
    DSMAX=5e-3,
    STOP={},
)


print("\033[32m ======== STARTING STEP 3============= \033[0m")
# ============================================================
# Step 3: Period-1 limit cycle branch from HB1
# ============================================================

p1_sols, p1_cont = ode.run(
    origin=eq_cont,
    starting_point="HB1",
    name="period1",
    bidirectional=False,
    ICP=["ros/RosslerOperator/a", 11],  # 11 = period T
    RL0=0.1,
    RL1=MAX_A,
    IPS=2,
    ISP=2,
    ISW=-1,
    NMX=8000,
    DS=1e-3,
    DSMIN=1e-7,
    DSMAX=5e-3,
    NTST=40,
    NCOL=4,
    STOP={},
)

# ============================================================
# Step 4: Period-2 branch from PD1
# ============================================================

p2_sols_0, p2_cont_0 = ode.run(
    origin=p1_cont,
    starting_point="PD1",
    name="period2_0",
    bidirectional=True,
    ICP=["ros/RosslerOperator/a", 11],
    RL0=0.1,
    RL1=MAX_A,
    IPS=2,
    ISP=2,
    ISW=-1,
    NMX=8000,
    DS=1e-3,
    DSMIN=1e-7,
    DSMAX=5e-3,
    NTST=80,
    NCOL=4,
    STOP={},
)


p2_sols_1, p2_cont_1 = ode.run(
    origin=p1_cont,
    starting_point="PD1",
    name="period2_1",
    bidirectional=True,
    ICP=["ros/RosslerOperator/a", 11],
    RL0=0.1,
    RL1=MAX_A,
    IPS=2,
    ISP=2,
    ISW=-1,
    NMX=8000,
    DS=-1e-3,
    DSMIN=1e-7,
    DSMAX=5e-3,
    NTST=80,
    NCOL=4,
    STOP={},
)


# # ============================================================
# # Step 5: Period-4 branch from PD1 on period-2 branch
# # ============================================================

# p4_sols, p4_cont = ode.run(
#     origin=p2_cont,
#     starting_point="PD1",
#     name="period4",
#     bidirectional=True,
#     ICP=["ros/RosslerOperator/a", 11],
#     RL0=0.1,
#     RL1=MAX_A,
#     IPS=2,
#     ISP=2,
#     ISW=-1,
#     NMX=8000,
#     DS=5e-4,
#     DSMIN=1e-8,
#     DSMAX=1e-3,
#     NTST=160,
#     NCOL=4,
#     STOP={},
# )


# ============================================================
# Step 6: Plot
# ============================================================

fig, ax = plt.subplots()

ode.plot_continuation(
    "ros/RosslerOperator/a",
    "ros/RosslerOperator/p",
    cont="eq_branch",
    ax=ax,
)

# for name in ["period1", "period2", "period4"]:
for name in ["period1", "period2_0", "period2_1"]:
    ode.plot_continuation(
        "ros/RosslerOperator/a",
        "ros/RosslerOperator/p",
        cont=name,
        ax=ax,
    )

ax.set_xlabel("a")
ax.set_ylabel("p")
ax.set_title("Rössler period-doubling cascade (b=2, c=4)")
plt.show()


# ============================================================
# Step 7: Close session
# ============================================================

ode.close_session(clear_files=False)
