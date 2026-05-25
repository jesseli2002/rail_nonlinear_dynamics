import numpy as np

# === Knudsen et al. (1992) Table 1 parameters ===
m = 1022.0  # kg,   mass of wheelaxle
I = 678.0  # kg m^2, moment of inertia
a = 0.716  # m,    half track gauge
G = 808e6  # Pa,   shear modulus
a_e = 6.578e-3  # m,    major semiaxis of contact ellipse
b_e = 3.934e-3  # m,    minor semiaxis of contact ellipse
k0 = 1.460e6  # N/m, flange spring constant
k1 = 1.823e4  # N/m,  lateral spring constant
k2 = 0  # Nm/rad, yaw spring constant
Psi = 0.54219  # -,    Hertz contact coefficient
Phi = 0.60252  # -,    Hertz contact coefficient
r0 = 0.4572  # m,    centred wheel rolling radius
lam = 0.05  # -,    conicity
mu = 0.15  # -,    coefficient of friction
muN = 10e3  # N,    mu * N (normal force product)
delta = 9.1e-3  # m, deadband
c1 = 5000  # N/(m/s), lateral damping coefficient

# Reference speed for nondimensionalization (Hopf bifurcation is at ~10.05 m/s)
V0 = 10.0  # m/s

kappa = G * np.pi * a_e * b_e / muN  # -,   creep force scaling
T = np.sqrt(m / (2 * k1))  # s,   time scale

p_tilde = T * V0 * Psi / kappa
q_tilde = T * V0 * Phi / (a * kappa)
delta_tilde = delta / p_tilde

r_tilde = T * V0 * Phi / (a * Psi)
A_tilde = muN * kappa / (Psi * k1 * T * V0)
B_tilde = 2 * a**2 * T * kappa * muN / (I * Phi * V0)
Lambda = lam * a * Psi**2 / (r0 * Phi**2)

C1 = c1 / float(np.sqrt(2 * m * k1))

x0 = 0.01  # intiial value for X tilde
v0 = 0.5  # initial value for V tilde
xi_y = r_tilde * Lambda * v0

print(f"{xi_y=}")

print(f"Derived quantities:")
print(f"  kappa   = {kappa:.8g}")
print(f"  T       = {T:.8g} s")
print()
print(f"Dimensionless parameters:")
print(f"  r_tilde = {r_tilde:.8g}")
print(f"  A_tilde = {A_tilde:.8g}")
print(f"  B_tilde = {B_tilde:.8g}")
print(f"  Lambda  = {Lambda:.8g}")
print(f"{C1=}")
print()
print(f"Scaling variables:")
print(f"  p_tilde = {p_tilde:.8g}  (x = p_tilde * X_tilde)")
print(f"  q_tilde = {q_tilde:.8g}  (phi = q_tilde * phi_tilde)")
print(f"  delta_tilde = {delta_tilde:.8g}  (delta = p_tilde * delta_tilde)")
