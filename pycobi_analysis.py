from pycobi import ODESystem
from pyrates.frontend.template import from_yaml

import matplotlib.pyplot as plt
from pathlib import Path
import os

# -----------------------------
# Paths
# -----------------------------

PROJECT_DIR = Path(__file__).parent.resolve()
AUTO_DIR = Path("/home/jli/auto-07p")

OUTPUT_DIR = PROJECT_DIR / "results"
OUTPUT_DIR.mkdir(exist_ok=True)

os.chdir(PROJECT_DIR)


# -----------------------------
# PyRates / PyCoBi setup
# -----------------------------
template = from_yaml(str(PROJECT_DIR / "slip_coupled_oscillator") + "/SCO")

sco = ODESystem.from_template(
    template,
    working_dir=str(PROJECT_DIR / "working_dir"),
    auto_dir=str(AUTO_DIR),
    init_cont=False,
)


# -----------------------------
# Parameter indices
# -----------------------------

PAR_V = 1
PAR_A = 2
PAR_B = 3
PAR_LAM = 4
PAR_EPS = 5
PAR_TIME = 14

TIME_NAME = "PAR(14)"
V_NAME = "PAR(1)"

U_X = "U(1)"
U_X_DOT = "U(2)"
U_PHI = "U(3)"
U_PHI_DOT = "U(4)"


# -----------------------------
# Fixed model parameters
# -----------------------------

A_FIXED = 1.0
B_FIXED = 1.0
LAM_FIXED = 1.0
EPS_FIXED = 1.0

# Sweep only v
V_VALUES = [
    0.2,
    0.5,
    0.8,
    1.0,
    1.2,
    1.5,
    2.0,
]


# -----------------------------
# Helper: safe plotting
# -----------------------------


def save_plot(x, y, cont, title, xlabel, ylabel, filename):
    fig, ax = plt.subplots(figsize=(7, 5))

    try:
        sco.plot_continuation(
            x,
            y,
            cont=cont,
            ax=ax,
        )
    except KeyError as e:
        print(f"Could not plot {cont}: missing key {e}")
        plt.close(fig)
        return
    except Exception as e:
        print(f"Could not plot {cont}: {e}")
        plt.close(fig)
        return

    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True)

    # PyCoBi may call legend internally, but this avoids adding our own empty legend.
    handles, labels = ax.get_legend_handles_labels()
    if labels:
        ax.legend()

    fig.tight_layout()

    out = OUTPUT_DIR / filename
    fig.savefig(out, dpi=200)
    plt.close(fig)

    print(f"Saved plot: {out}")


# -----------------------------
# 1. Run IVP for each v
# -----------------------------

print("\nRunning IVP sweeps over v...")

for v in V_VALUES:
    cont_name = f"ivp:v={v:g}"

    print(f"\nRunning {cont_name}...")

    # Refer to auto07-p manual for what these variable names mean (Chapter 10, Description of AUTO-Constants)
    sco.run(
        name=cont_name,
        c="ivp",
        IPS=-2,
        ICP=PAR_TIME,
        # Fixed parameters
        PAR={
            PAR_V: v,
            PAR_A: A_FIXED,
            PAR_B: B_FIXED,
            PAR_LAM: LAM_FIXED,
            PAR_EPS: EPS_FIXED,
        },
        DS=1e-2,
        DSMAX=1e-1,
        NMX=9000,
        NPR=20,
        UZR={PAR_TIME: 200.0},
    )


# -----------------------------
# 2. Print maps
# -----------------------------

print("\nAvailable PyCoBi maps, if present:")

if hasattr(sco, "_var_map"):
    print("_var_map:")
    print(sco._var_map)

if hasattr(sco, "_var_map_inv"):
    print("_var_map_inv:")
    print(sco._var_map_inv)


# -----------------------------
# 3. Save individual time plots
# -----------------------------

print("\nSaving individual time plots...")

for v in V_VALUES:
    cont_name = f"ivp:v={v:g}"
    safe_v = str(v).replace(".", "p")

    save_plot(
        TIME_NAME,
        U_X,
        cont_name,
        f"Time integration: x vs t, v={v:g}",
        "t",
        "x",
        f"sco_ivp_x_vs_t_v_{safe_v}.png",
    )

    save_plot(
        TIME_NAME,
        U_PHI,
        cont_name,
        f"Time integration: phi vs t, v={v:g}",
        "t",
        "phi",
        f"sco_ivp_phi_vs_t_v_{safe_v}.png",
    )


exit()

# -----------------------------
# 4. Optional: overlay x(t) for all v
# -----------------------------

print("\nSaving overlay plots...")

fig, ax = plt.subplots(figsize=(8, 5))

for v in V_VALUES:
    cont_name = f"ivp:v={v:g}"

    try:
        sco.plot_continuation(
            TIME_NAME,
            U_X,
            cont=cont_name,
            ax=ax,
        )
    except Exception as e:
        print(f"Could not add {cont_name} to x overlay: {e}")

ax.set_title("Time integration: x vs t for different v")
ax.set_xlabel("t")
ax.set_ylabel("x")
ax.grid(True)

fig.tight_layout()
out = OUTPUT_DIR / "sco_ivp_x_vs_t_all_v.png"
fig.savefig(out, dpi=200)
plt.close(fig)
print(f"Saved plot: {out}")


fig, ax = plt.subplots(figsize=(8, 5))

for v in V_VALUES:
    cont_name = f"ivp:v={v:g}"

    try:
        sco.plot_continuation(
            TIME_NAME,
            U_PHI,
            cont=cont_name,
            ax=ax,
        )
    except Exception as e:
        print(f"Could not add {cont_name} to phi overlay: {e}")

ax.set_title("Time integration: phi vs t for different v")
ax.set_xlabel("t")
ax.set_ylabel("phi")
ax.grid(True)

fig.tight_layout()
out = OUTPUT_DIR / "sco_ivp_phi_vs_t_all_v.png"
fig.savefig(out, dpi=200)
plt.close(fig)
print(f"Saved plot: {out}")


# -----------------------------
# 5. Save PyCoBi state
# -----------------------------

try:
    sco.to_file(str(OUTPUT_DIR / "sco.pkl"))
    print(f"Saved PyCoBi object: {OUTPUT_DIR / 'sco.pkl'}")
except Exception as e:
    print(f"Could not save PyCoBi object: {e}")


print("\nDone.")
