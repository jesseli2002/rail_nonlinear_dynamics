# https://pycobi.readthedocs.io/en/latest/simple_example.html
from pycobi import ODESystem

# path to YAML model definition
model = "model_templates.neural_mass_models.qif"

# installation directory of auto-07p
auto_dir = "~/auto-07p"

# ODESystem initialization
ode = ODESystem.from_yaml(model, auto_dir=auto_dir)

# # https://github.com/pyrates-neuroscience/PyCoBi/issues/3
# ode = ODESystem(eq_file="system_equations", auto_dir=auto_dir)
