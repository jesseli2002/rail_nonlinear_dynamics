"""
Quick script to check if plt.show() correctly displays graphics with WSL
"""

import matplotlib.pyplot as plt
import numpy as np

fig, ax = plt.subplots()
x = np.linspace(0, 1, 100)
ax.plot(x, x**2)
plt.show()
