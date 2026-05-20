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
template = from_yaml(str(PROJECT_DIR / "slip_coupled_oscillator") + "/SCO")

sco = ODESystem.from_template(
    template,
    working_dir=str(PROJECT_DIR / "working_dir"),
    auto_dir=AUTO_DIR,
    # init_cont=True,
    # Integration defaults ========
    # NMX: maximum number of continuation steps for the initial integration.
    NMX=20000,
    # NPR: save a solution point every NPR steps (controls output density). Note: Setting this too high (e.g. 100) mean lead to poor resolution in the resulting plots
    NPR=10,
)

sco.plot_continuation("t", "p/SCO_op/x", cont=0)
plt.xlabel("t")
plt.ylabel("x")
plt.title("Initial integration")
plt.show()
