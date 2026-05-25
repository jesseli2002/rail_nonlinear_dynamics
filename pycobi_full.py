from pycobi import ODESystem
from pyrates.frontend.template import from_yaml

import matplotlib.pyplot as plt
from pathlib import Path
import os

from dumb_dir_listing import AUTO_DIR

# -----------------------------
# Paths
# -----------------------------

PROJECT_DIR = Path(__file__).parent.resolve()

OUTPUT_DIR = PROJECT_DIR / "results"
OUTPUT_DIR.mkdir(exist_ok=True)

os.chdir(PROJECT_DIR)


# -----------------------------
# PyRates / PyCoBi setup
# -----------------------------
template = from_yaml(str(PROJECT_DIR / "sco_full") + "/SCO")

sco = ODESystem.from_template(
    template,
    working_dir=str(PROJECT_DIR / "working_dir"),
    auto_dir=AUTO_DIR,
    init_cont=True,
    # Integration defaults ========
    # NMX: maximum number of continuation steps for the initial integration.
    NMX=20000,
    # NPR: save a solution point every NPR steps (controls output density). Note: Setting this too high (e.g. 100) mean lead to poor resolution in the resulting plots
    NPR=100,
)

# # coordnames gives column names in fort.7
# sco.auto_solutions[0].data[0].coordnames
# # coordarray gives data, probably the raw continuation data
# sco.auto_solutions[0].data[0].coordarray

# sco.plot_continuation("t", "p/SCO_op/x", cont=0)
# plt.xlabel("t")
# plt.ylabel("x")
# plt.title("Initial integration")
# plt.show()

alpha_sols, alpha_cont = sco.run(
    origin=0,
    starting_point="EP",
    name="alpha_trivial",
    bidirectional=True,
    # ICP: the "free" parameter AUTO varies along the branch
    ICP="p/SCO_op/v",
    # RL0, RL1: lower and upper bounds on the free parameter r.
    RL0=0,
    RL1=2,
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
    NPR=100,  # output density
    # DS: initial step size in pseudo-arclength along the branch.
    # DSMIN, DSMAX: bounds on the adaptive step size.
    # Small DS here helps AUTO resolve the branch point near r = 0 accurately.
    DS=1e-4,
    DSMIN=1e-9,
    DSMAX=1e-3,
    # UZR: user-defined "label" points — AUTO will mark and save a solution
    #   whenever the free parameter passes through these values.
    # UZR={"duff/PitchforkOperator/r": 0.0},
    # STOP: conditions that cause AUTO to stop early. Empty dict means no
    #   early stopping; AUTO runs until NMX steps or the RL bounds are hit.
    STOP={},
    # LAB=1,  # reset label number?
)


fig, ax = plt.subplots()
sco.plot_continuation(
    "p/SCO_op/v",
    "p/SCO_op/x",
    cont="alpha_trivial",
    ax=ax,
)
ax.set_xlabel("v")
ax.set_ylabel("x equilibrium")
ax.set_title("Some sort of plot")
plt.show()
exit()

print("\033[32m ======== STARTING HOPF BIFURCATION CONTINUATION ============= \033[0m")


# --- Continuation from Hopf bifurcation point ---
lc_sols, lc_cont = sco.run(
    origin="alpha_trivial",  # branch we found the HB on
    starting_point="HB1",  # first Hopf bifurcation point
    name="limit_cycles",
    bidirectional=True,
    ICP=["p/SCO_op/v", 11],  # free param + period (index 11 is AUTO's period)
    # ICP="p/SCO_op/v",  # free param + period (index 11 is AUTO's period)
    RL0=0,
    RL1=4,
    IPS=2,  # periodic orbit continuation
    ISP=2,
    ISW=-1,  # branch switch at bifurcation point
    NMX=8000,
    NPR=5,
    DS=1e-6,
    DSMIN=1e-11,
    DSMAX=1e-2,
    NTST=60,
    STOP={},
)

fig, ax = plt.subplots()
sco.plot_continuation(
    "p/SCO_op/v",
    "p/SCO_op/x",
    cont="alpha_trivial",
    ax=ax,
)
sco.plot_continuation(
    "p/SCO_op/v",
    "p/SCO_op/x",
    cont="limit_cycles",
    ax=ax,
)
ax.set_xlabel("v")
ax.set_ylabel("x equilibrium")
ax.set_title("Some sort of plot")
plt.show()
