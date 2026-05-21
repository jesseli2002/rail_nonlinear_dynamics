"""
Hopf bifurcation demo using the Stuart-Landau oscillator:

    a' = mu*a - b - a*(a^2 + b^2)
    b' = a + mu*b - b*(a^2 + b^2)

In polar coordinates this is r' = mu*r - r^3, so:
  - mu < 0: stable equilibrium at the origin
  - mu = 0: supercritical Hopf bifurcation
  - mu > 0: stable limit cycle of radius sqrt(mu)

Strategy:
  1. Continue the trivial equilibrium branch in mu, detecting the Hopf point (HB1).
  2. Branch-switch from HB1 onto the limit cycle branch using IPS=2 (periodic orbit
     continuation) and ISW=-1.

Note on ICP for periodic orbit continuation:
  AUTO always needs the orbit period T as a second free variable when IPS=2.
  In AUTO's internal numbering, T is parameter index 11.  PyCoBi may add it
  automatically for some model types, but passing it explicitly as shown below
  is safe and avoids a "wrong number of free parameters" error.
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
yaml_path = str(PROJECT_DIR) + "/demo_hopf/HopfCircuit"

ode = ODESystem.from_yaml(
    str(yaml_path),
    auto_dir=AUTO_DIR,
    working_dir=str(working_dir),
    # Start on the trivial equilibrium. A small nonzero a helps the
    # integrator initialise, but a=0 exactly also works for this system.
    node_vars={
        "hopf/HopfOperator/a": 0.0,
        "hopf/HopfOperator/b": 0.0,
        "hopf/HopfOperator/mu": -0.5,
    },
    NMX=2000,
    NPR=10,
)


# ============================================================
# Step 2: Continue the equilibrium branch in mu
# ============================================================
#
# The origin (a=0, b=0) is an equilibrium for all mu.
# AUTO will detect the Hopf bifurcation and label it HB1.

eq_sols, eq_cont = ode.run(
    origin=0,
    starting_point="EP",
    name="eq_branch",
    bidirectional=True,
    ICP="hopf/HopfOperator/mu",
    RL0=-1.0,
    RL1=1.0,
    IPS=1,  # equilibrium continuation
    ISP=2,  # detect all special points (HB, LP, BP)
    ISW=1,  # normal continuation, no switching
    NMX=8000,
    DS=1e-3,
    DSMIN=1e-9,
    DSMAX=1e-2,
    STOP={},
)


fig, ax = plt.subplots()
ode.plot_continuation(
    "hopf/HopfOperator/mu",
    "hopf/HopfOperator/a",
    cont="eq_branch",
    ax=ax,
)
plt.show()


# ============================================================
# Step 3: Branch-switch from HB1 onto the limit cycle branch
# ============================================================
#
# IPS=2 switches AUTO to periodic orbit (limit cycle) continuation.
# ISW=-1 requests a branch switch at the bifurcation point.
# ICP must include 11 (the orbit period T) as a second free variable;
# this is required by AUTO for any IPS=2 run.
#
# If this produces NaNs immediately, try:
#   - Smaller DS (e.g. 1e-4 or 1e-5)
#   - Larger NTST (e.g. 40 or 60) for a finer collocation mesh
#   - ISW=2 instead of ISW=-1 (convention differs across AUTO versions)

lc_sols, lc_cont = ode.run(
    origin=eq_cont,
    starting_point="HB1",
    name="lc_branch",
    bidirectional=True,
    ICP=["hopf/HopfOperator/mu", 11],  # 11 = period T
    RL0=-0.1,
    RL1=1.0,
    IPS=2,  # periodic orbit continuation
    ISP=2,
    ISW=-1,  # branch switch onto limit cycle branch
    NMX=8000,
    DS=1e-3,
    DSMIN=1e-9,
    DSMAX=1e-2,
    NTST=30,  # number of collocation intervals
    NCOL=4,  # collocation order (default)
    STOP={},
)


# ============================================================
# Step 4: Plot equilibrium and limit cycle branches together
# ============================================================
#
# plot_continuation for a periodic orbit branch plots the L2 norm of the
# orbit by default. To show max/min amplitude, extract the data manually
# (see the manual_plot() example in demo_pitchfork.py for a template).

fig, ax = plt.subplots()

ode.plot_continuation(
    "hopf/HopfOperator/mu",
    "hopf/HopfOperator/a",
    cont="eq_branch",
    ax=ax,
)

ode.plot_continuation(
    "hopf/HopfOperator/mu",
    "hopf/HopfOperator/a",
    cont="lc_branch",
    ax=ax,
)

ax.set_xlabel(r"$\mu$")
ax.set_ylabel("a")
ax.set_title("Supercritical Hopf bifurcation (Stuart-Landau)")
plt.show()


# ============================================================
# Step 5: Close session
# ============================================================

ode.close_session(clear_files=False)
