"""
Goal: Create pitchfork diagram of basic equation x' = r + max([x**3, -x**3])
"""

from pycobi import ODESystem
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import numpy as np

from dumb_dir_listing import AUTO_DIR
from pathlib import Path

# ============================================================
# Step 1: Paths and model loading
# ============================================================

PROJECT_DIR = Path(__file__).parent.resolve()

working_dir = PROJECT_DIR / "working_dir"
yaml_path = str(PROJECT_DIR) + "/demo_piecewise/PitchforkCircuit"

ode = ODESystem.from_yaml(
    str(yaml_path),
    auto_dir=AUTO_DIR,
    working_dir=str(working_dir),
    # Start exactly on the trivial equilibrium branch.
    #
    # x = 0 and v = 0 is an equilibrium for every alpha.
    # This is the branch from which the nonzero branches emerge.
    node_vars={
        "duff/PitchforkOperator/x": 1.0,
        "duff/PitchforkOperator/r": -1.0,
    },
    # NMX: maximum number of continuation steps for the initial integration.
    # NPR: save a solution point every NPR steps (controls output density).
    NMX=2000,
    NPR=100,
)


# ============================================================
# Step 2: Optional check of the initial branch
# ============================================================

# ode.plot_continuation("t", "duff/PitchforkOperator/x", cont=0)
# plt.xlabel("t")
# plt.ylabel("x")
# plt.title("Initial integration: x stays on the trivial equilibrium")
# plt.show()


# ============================================================
# Step 3: Continue the trivial branch in r
# ============================================================

alpha_sols, alpha_cont = ode.run(
    origin=0,
    starting_point="EP",
    name="r_one",
    bidirectional=True,
    # ICP: the "free" parameter AUTO varies along the branch — here, r.
    ICP="duff/PitchforkOperator/r",
    # RL0, RL1: lower and upper bounds on the free parameter r.
    RL0=-3.0,
    RL1=3.0,
    # IPS=1: steady-state (equilibrium) continuation.
    #   Other values select periodic orbit continuation, time integration, etc.
    IPS=1,
    # ISP=2: detect and label all special points (branch points, Hopf points,
    #   limit points). This is what lets us find and switch at BP1 later.
    ISP=2,
    # ISW=1: normal continuation along the current branch, no switching.
    ISW=1,
    # NMX: maximum number of continuation steps.
    NMX=8000,
    # DS: initial step size in pseudo-arclength along the branch.
    # DSMIN, DSMAX: bounds on the adaptive step size.
    # Small DS here helps AUTO resolve the branch point near r = 0 accurately.
    DS=1e-6,
    DSMIN=1e-9,
    DSMAX=1e-3,
    # UZR: user-defined "label" points — AUTO will mark and save a solution
    #   whenever the free parameter passes through these values.
    #   Here we mark r = 0 so we can verify the branch point location.
    UZR={"duff/PitchforkOperator/r": 0.0},
    # STOP: conditions that cause AUTO to stop early. Empty dict means no
    #   early stopping; AUTO runs until NMX steps or the RL bounds are hit.
    STOP={},
)


# ============================================================
# Plot branch
# ============================================================

fig, ax = plt.subplots()
ode.plot_continuation(
    "duff/PitchforkOperator/r",
    "duff/PitchforkOperator/x",
    cont="r_one",
    ax=ax,
)
ax.set_xlabel("r")
ax.set_ylabel("x")
ax.set_title("Pitchfork: trivial branch before branch switching")
plt.show()
