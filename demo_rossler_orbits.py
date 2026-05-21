"""
Rössler system verification: stable fixed point → Hopf → period-doubling cascade → chaos.

System:
    p' = -q - r
    q' = p + a*q
    r' = b + r*(p - c)

Parameters b=2, c=4 fixed. Hopf bifurcation at a ≈ 0.125.
Period-doubling cascade for a ∈ [0.126, 0.43].

Adjust the `cases` list below to explore different values of a.
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp


def rossler(t, state, a, b, c):
    p, q, r = state
    return [-q - r, p + a * q, b + r * (p - c)]


B, C = 2.0, 4.0

# --- Adjust these freely ---
cases = [
    (0.07, "stable fixed point (a = {a})"),
    (0.15, "period-1 (a = {a})"),
    (0.36, "period-2 (a = {a})"),
    (0.38, "period-4 (a = {a})"),
    (0.42, "chaos (a = {a})"),
    (0.43, "explore (a = {a})"),
]

END_TIME = 1500
PLOT_WINDOW = 200  # how much of the tail to show

fig, axes = plt.subplots(3, 2, figsize=(10, 8), sharex=False)
axes_flat = axes.flatten()

for ax_idx, (ax, (a, label)) in enumerate(zip(axes_flat, cases)):
    sol = solve_ivp(
        rossler,
        [0, END_TIME],
        [1.0, 0.0, 0.0],
        args=(a, B, C),
        method="RK45",
        rtol=1e-7,
        atol=1e-9,
        dense_output=True,
    )
    t_plot = np.linspace(END_TIME - PLOT_WINDOW, END_TIME, 5000)
    p_plot = sol.sol(t_plot)[0]
    ax.plot(t_plot, p_plot)
    ax.set_title(label.format(a=a))
    ax.set_ylabel("p")
    ax.set_xlabel("t")

    if ax_idx == 0:
        ax.set_ylim([0, np.max(p_plot) * 1.1])

fig.suptitle("Rössler system: b=2, c=4, varying a", y=1.01)
plt.tight_layout()
plt.show()
