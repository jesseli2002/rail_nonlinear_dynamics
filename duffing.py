"""
Duffing Oscillator: AUTO-style branch switching
==============================================

Goal
----

We want to recover the pitchfork-like equilibrium structure of the
autonomous Duffing oscillator:

    x' = v
    v' = -delta*v - alpha*x - beta_c*x^3

Equilibria satisfy:

    v = 0
    x * (alpha + beta_c*x^2) = 0

So the equilibrium branches are:

    x = 0

and, for alpha < 0,

    x = +sqrt(-alpha / beta_c)
    x = -sqrt(-alpha / beta_c)

AUTO follows one branch at a time. Therefore, to get the pitchfork in
a more AUTO-style way, we first follow the trivial branch x = 0, detect
the branch point near alpha = 0, and then branch-switch from that point.
"""

from pycobi import ODESystem
import matplotlib.pyplot as plt

from dumb_dir_listing import AUTO_DIR
from pathlib import Path

# ============================================================
# Step 1: Paths and model loading
# ============================================================

PROJECT_DIR = Path(__file__).parent.resolve()

working_dir = PROJECT_DIR / "working_dir"
yaml_path = str(PROJECT_DIR) + "/duffing/DuffingCircuit"

ode = ODESystem.from_yaml(
    str(yaml_path),
    auto_dir=AUTO_DIR,
    working_dir=str(working_dir),
    # Start exactly on the trivial equilibrium branch.
    #
    # x = 0 and v = 0 is an equilibrium for every alpha.
    # This is the branch from which the nonzero branches emerge.
    node_vars={
        "duff/DuffingOperator/x": 0.0,
        "duff/DuffingOperator/v": 0.0,
        "duff/DuffingOperator/alpha": -1.0,
        "duff/DuffingOperator/delta": 0.2,
        "duff/DuffingOperator/bet": 1.0,
    },
    # Initial integration settings.
    #
    # Since we start exactly at an equilibrium, the initial trajectory will
    # be constant. That is fine here: we deliberately want the trivial branch.
    NMX=20000,
    NPR=100,
)


# ============================================================
# Step 2: Optional check of the initial branch
# ============================================================

ode.plot_continuation("t", "duff/DuffingOperator/x", cont=0)
plt.xlabel("t")
plt.ylabel("x")
plt.title("Initial integration: x stays on the trivial equilibrium")
plt.show()


# ============================================================
# Step 3: Continue the trivial branch in alpha
# ============================================================

alpha_sols, alpha_cont = ode.run(
    origin=0,
    starting_point="EP",
    name="alpha_trivial",
    bidirectional=True,
    # Continue in alpha.
    ICP="duff/DuffingOperator/alpha",
    # Continue through alpha = 0.
    # The pitchfork point is expected around alpha = 0.
    RL0=-3.0,
    RL1=3.0,
    # Stationary solution continuation.
    IPS=1,
    # Detect limit points.
    ILP=1,
    # Detect bifurcations/special points.
    # This is important because we want AUTO to label the pitchfork point
    # as a branch point, probably BP1.
    ISP=2,
    # Normal continuation, no branch switching yet.
    ISW=1,
    # Standard numerical settings.
    NTST=100,
    NCOL=4,
    IAD=3,
    IPLT=0,
    NBC=0,
    NINT=0,
    NMX=8000,
    NPR=20,
    MXBF=20,
    IID=2,
    ITMX=40,
    ITNW=40,
    NWTN=12,
    JAC=0,
    EPSL=1e-7,
    EPSU=1e-7,
    EPSS=1e-5,
    # Small initial step size helps resolve the branch point near alpha = 0.
    DS=1e-3,
    DSMIN=1e-9,
    DSMAX=2e-2,
    IADS=1,
    THL={},
    THU={},
    # Ask AUTO to mark alpha=0 as a user point as well.
    # This helps us verify that the continuation passed through the
    # expected bifurcation location.
    UZR={"duff/DuffingOperator/alpha": 0.0},
    STOP={},
)


# ============================================================
# Step 4: Plot the trivial branch
# ============================================================

fig, ax = plt.subplots()

ode.plot_continuation(
    "duff/DuffingOperator/alpha",
    "duff/DuffingOperator/x",
    cont="alpha_trivial",
    ax=ax,
)

ax.set_xlabel("alpha")
ax.set_ylabel("x")
ax.set_title("Duffing: trivial branch before branch switching")
plt.show()


# ============================================================
# Step 5: Branch-switch from BP1
# ============================================================
#
# This is the key AUTO-style step.
#
# If AUTO detected the pitchfork point, it should label it as BP1.
# Then ISW=-1 asks AUTO to switch from the original branch onto a
# secondary branch.
#
# If this fails with something like "BP1 not found", then AUTO did not
# detect the branch point. In that case, see the troubleshooting notes below.

branch_sols, branch_cont = ode.run(
    origin=alpha_cont,
    starting_point="BP1",
    name="alpha_branch",
    bidirectional=True,
    # Continue in the same parameter, alpha.
    ICP="duff/DuffingOperator/alpha",
    RL0=-3.0,
    RL1=1.0,
    # Still equilibrium continuation.
    IPS=1,
    # Branch switching.
    ISW=-1,
    # Continue detecting special points.
    ILP=1,
    ISP=2,
    NTST=100,
    NCOL=4,
    IAD=3,
    IPLT=0,
    NBC=0,
    NINT=0,
    NMX=8000,
    NPR=20,
    MXBF=20,
    IID=2,
    ITMX=40,
    ITNW=40,
    NWTN=12,
    JAC=0,
    EPSL=1e-7,
    EPSU=1e-7,
    EPSS=1e-5,
    # This may need adjustment.
    # If the switched branch goes the wrong way or immediately fails,
    # try DS=-1e-3.
    DS=1e-3,
    DSMIN=1e-9,
    DSMAX=2e-2,
    IADS=1,
    THL={},
    THU={},
    UZR={"duff/DuffingOperator/alpha": -1.0},
    STOP={},
)


# ============================================================
# Step 6: Plot both branches together
# ============================================================

fig, ax = plt.subplots()

ode.plot_continuation(
    "duff/DuffingOperator/alpha",
    "duff/DuffingOperator/x",
    cont="alpha_trivial",
    ax=ax,
)

ode.plot_continuation(
    "duff/DuffingOperator/alpha",
    "duff/DuffingOperator/x",
    cont="alpha_branch",
    ax=ax,
    ignore=["UZ"],
)

ax.set_xlabel("alpha")
ax.set_ylabel("x")
ax.set_title("Duffing: AUTO-style branch switching from BP1")
plt.show()


# ============================================================
# Step 7: Try the opposite branch direction if needed
# ============================================================
#
# AUTO may switch to only one of the two nonzero branches.
# To try the opposite side, repeat branch switching with negative DS.
#
# Uncomment this block if the first switched branch only gives one side
# and you want to try the mirrored branch.

# branch_sols_2, branch_cont_2 = ode.run(
#     origin=alpha_cont,
#     starting_point="BP1",
#     name="alpha_branch_opposite",
#     bidirectional=True,
#
#     ICP="duff/DuffingOperator/alpha",
#     RL0=-3.0,
#     RL1=1.0,
#
#     IPS=1,
#     ISW=-1,
#     ILP=1,
#     ISP=2,
#
#     NTST=100,
#     NCOL=4,
#     IAD=3,
#     IPLT=0,
#     NBC=0,
#     NINT=0,
#
#     NMX=8000,
#     NPR=20,
#     MXBF=20,
#
#     IID=2,
#     ITMX=40,
#     ITNW=40,
#     NWTN=12,
#     JAC=0,
#
#     EPSL=1e-7,
#     EPSU=1e-7,
#     EPSS=1e-5,
#
#     DS=-1e-3,
#     DSMIN=1e-9,
#     DSMAX=2e-2,
#     IADS=1,
#
#     THL={},
#     THU={},
#     UZR={"duff/DuffingOperator/alpha": -1.0},
#     STOP={}
# )
#
# fig, ax = plt.subplots()
#
# ode.plot_continuation(
#     "duff/DuffingOperator/alpha",
#     "duff/DuffingOperator/x",
#     cont="alpha_trivial",
#     ax=ax,
# )
#
# ode.plot_continuation(
#     "duff/DuffingOperator/alpha",
#     "duff/DuffingOperator/x",
#     cont="alpha_branch",
#     ax=ax,
#     ignore=["UZ"],
# )
#
# ode.plot_continuation(
#     "duff/DuffingOperator/alpha",
#     "duff/DuffingOperator/x",
#     cont="alpha_branch_opposite",
#     ax=ax,
#     ignore=["UZ"],
# )
#
# ax.set_xlabel("alpha")
# ax.set_ylabel("x")
# ax.set_title("Duffing: both switched branches")
# plt.show()


# ============================================================
# Step 8: Close session
# ============================================================

ode.close_session(clear_files=False)
