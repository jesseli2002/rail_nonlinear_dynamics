"""
Goal: Create pitchfork diagram of basic equation x' = r*x - x^3

AUTO follows one branch at a time. Therefore, to get the pitchfork in
a more AUTO-style way, we first follow the trivial branch x = 0, detect
the branch point near r = 0, and then branch-switch from that point.

Note: The final graph may incorrectly mark the stability of the bifurcation diagram before/after the branch point. This seems to be because the set of points is not sampled finely enough in that region. In theory, decreasing the `DS` parameter should have solved it, but it doesn't seem to help. In practice, using a smaller `DSMAX` (maximum step size) helps, but comes at the cost of longer computation (since all step sizes need to be reduced).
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
yaml_path = str(PROJECT_DIR) + "/demo_pitchfork/PitchforkCircuit"

ode = ODESystem.from_yaml(
    str(yaml_path),
    auto_dir=AUTO_DIR,
    working_dir=str(working_dir),
    # Start exactly on the trivial equilibrium branch.
    #
    # x = 0 and v = 0 is an equilibrium for every alpha.
    # This is the branch from which the nonzero branches emerge.
    node_vars={
        "duff/PitchforkOperator/x": 0.0,
        "duff/PitchforkOperator/r": 1.0,
    },
    # NMX: maximum number of continuation steps for the initial integration.
    NMX=200,
    # NPR: save a solution point every NPR steps (controls output density). Note: Setting this too high (e.g. 100) mean lead to poor resolution in the resulting plots, but setting it too low can cause problems because fort.7 parsing breaks if more than 9999 points are used (LAB field runs out of space)
    NPR=10,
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
    name="alpha_trivial",
    bidirectional=True,
    # ICP: the "free" parameter AUTO varies along the branch — here, r.
    ICP="duff/PitchforkOperator/r",
    # RL0, RL1: lower and upper bounds on the free parameter r.
    RL0=-1.0,
    RL1=1.0,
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
# Step 4: Plot the trivial branch
# ============================================================

# fig, ax = plt.subplots()
# ode.plot_continuation(
#     "duff/PitchforkOperator/r",
#     "duff/PitchforkOperator/x",
#     cont="alpha_trivial",
#     ax=ax,
# )
# ax.set_xlabel("r")
# ax.set_ylabel("x")
# ax.set_title("Pitchfork: trivial branch before branch switching")
# plt.show()


def manual_plot():
    """
    Reproduces what plot_continuation does under the hood, at least for this case. Can be used as sample code to figure out how to pull out the underlying data.
    """
    # ==================
    fig, ax = plt.subplots()
    results, vmap = ode.extract(
        [
            "duff/PitchforkOperator/r",
            "duff/PitchforkOperator/x",
            "stability",
            "bifurcation",
        ],
        cont="alpha_trivial",
    )
    x_key = vmap["duff/PitchforkOperator/r"]
    y_key = vmap["duff/PitchforkOperator/x"]

    x_data = results[x_key].values
    y_data = results[y_key].values
    stability = results["stability"].values

    # reshape to column vectors for hstack
    x_col = x_data.reshape(-1, 1)
    y_col = y_data.reshape(-1, 1)
    xy = np.hstack([x_col, y_col])

    # split into contiguous stable/unstable segments
    stability_int = np.asarray(stability, dtype=int)
    changes = np.diff(stability_int)
    idx_changes = np.append(np.where(changes != 0)[0] + 1, len(stability_int))

    lines, styles = [], []
    idx_old = 1
    for idx in idx_changes:
        lines.append(xy[idx_old - 1 : idx, :])
        styles.append("solid" if stability_int[idx_old] else "dotted")
        idx_old = idx

    line_col = LineCollection(
        segments=lines,
        linestyles=styles,
        colors="k",
    )
    ax.add_collection(line_col)
    ax.autoscale()
    ax.set_xlabel("r")
    ax.set_ylabel("x")
    ax.set_title("Pitchfork: Manually plotted")

    # Plot markers at actual computed points
    ax.scatter(np.squeeze(x_col), np.squeeze(y_col), marker="o", color="black")
    # plt.show()


# manual_plot()
# exit()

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
    ICP="duff/PitchforkOperator/r",
    RL0=-1.0,
    RL1=1.0,
    IPS=1,
    # ISW=-1: branch-switch. Instead of continuing along the branch that
    #   contains BP1, AUTO jumps onto the bifurcating branch at that point.
    ISW=-1,
    ISP=2,
    NMX=20000,
    DS=1e-5,
    DSMIN=1e-9,
    DSMAX=2e-4,
    UZR={"duff/PitchforkOperator/r": -1.0},
    STOP={},
)


# ============================================================
# Step 6: Plot both branches together
# ============================================================

# fig, ax = plt.subplots()
# ode.plot_continuation(
#     "duff/PitchforkOperator/r",
#     "duff/PitchforkOperator/x",
#     cont="alpha_trivial",
#     ax=ax,
# )
# ode.plot_continuation(
#     "duff/PitchforkOperator/r",
#     "duff/PitchforkOperator/x",
#     cont="alpha_branch",
#     ax=ax,
#     ignore=["UZ"],
# )
# ax.set_xlabel("r")
# ax.set_ylabel("x")
# ax.set_title("Pitchfork: AUTO-style branch switching from BP1")
# plt.show()


# ============================================================
# Step 7: Try the opposite branch direction if needed
# ============================================================
#
# AUTO may switch to only one of the two nonzero branches.
# To try the opposite side, repeat branch switching with negative DS.
#
# Uncomment this block if the first switched branch only gives one side
# and you want to try the mirrored branch.

branch_sols_2, branch_cont_2 = ode.run(
    origin=alpha_cont,
    starting_point="BP1",
    name="alpha_branch_opposite",
    bidirectional=True,
    ICP="duff/PitchforkOperator/r",
    RL0=-1.0,
    RL1=1.0,
    IPS=1,
    ISW=-1,
    ISP=2,
    NMX=8000,
    # DS is negative here: this is how we ask AUTO to try stepping in the
    # opposite initial direction, which typically gives the mirrored branch.
    DS=-1e-5,
    DSMIN=1e-9,
    DSMAX=2e-4,
    UZR={"duff/PitchforkOperator/r": -1.0},
    STOP={},
)

fig, ax = plt.subplots()

ode.plot_continuation(
    "duff/PitchforkOperator/r",
    "duff/PitchforkOperator/x",
    cont="alpha_trivial",
    ax=ax,
)

ode.plot_continuation(
    "duff/PitchforkOperator/r",
    "duff/PitchforkOperator/x",
    cont="alpha_branch",
    ax=ax,
    ignore=["UZ"],
)

ode.plot_continuation(
    "duff/PitchforkOperator/r",
    "duff/PitchforkOperator/x",
    cont="alpha_branch_opposite",
    ax=ax,
    ignore=["UZ"],
)

ax.set_xlabel("r")
ax.set_ylabel("x")
ax.set_title("Pitchfork: both switched branches")
plt.show()


# ============================================================
# Step 8: Close session
# ============================================================

ode.close_session(clear_files=False)
