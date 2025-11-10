#!/usr/bin/env python3
"""
Inkjet droplet model – Parts 1–3
Computes:
  Q1) time to reach paper center with V=0
  Q2) time to draw a vertical 'I' at 300 dpi
  Q3) staircase V(t) profile, per-pixel voltage, and min/max V
Also plots V(t) as a staircase (one step per droplet period).
"""

from __future__ import annotations
import math
import numpy as np
import matplotlib.pyplot as plt

# ---------------------------
# Given parameters (from prompt)
# ---------------------------
Vx = 20.0                 # m/s, horizontal velocity
D  = 3e-3                 # m, gun to paper distance
L1 = 0.5e-3               # m, capacitor length
L2 = 1.25e-3              # m, cap exit to paper
W  = 1e-3                 # m, plate gap
rho = 1000.0              # kg/m^3, water-like
d   = 84e-6               # m, droplet diameter
q   = -1.9e-10            # C, droplet charge (negative)
dpi = 300                 # dots per inch
page_height_in = 11.0     # inches

# ---------------------------
# Helpers
# ---------------------------
def droplet_mass(d_m: float, rho_kg_m3: float) -> float:
    """Mass of spherical droplet."""
    return (4.0/3.0) * math.pi * (d_m/2.0)**3 * rho_kg_m3

def compute_times(Vx_m_s: float, D_m: float, L1_m: float, L2_m: float):
    """Return (T_inside, t2, t_center)."""
    T_inside = L1_m / Vx_m_s         # time inside capacitor
    t2 = L2_m / Vx_m_s               # drift time after cap to paper
    t_center = D_m / Vx_m_s          # total time to reach paper center when V=0
    return T_inside, t2, t_center

def voltage_gain_K(m_kg: float, q_C: float, W_m: float, T_inside_s: float, t2_s: float) -> float:
    """Gain K so that V = K * y (deflection y at paper)."""
    return m_kg * W_m / (q_C * T_inside_s * t2_s)

# ---------------------------
# Core calculations
# ---------------------------
m = droplet_mass(d, rho)
T_inside, t2, t_center = compute_times(Vx, D, L1, L2)

# Part 1: time to reach center when V=0
Q1_seconds = t_center

# Part 2: time to draw 11" vertical I at 300 dpi
N_pixels = int(page_height_in * dpi)        # 11 * 300 = 3300 droplets
period_per_drop = T_inside                  # update once per droplet (when the prev one exits cap)
time_to_draw_I = N_pixels * period_per_drop
Q2_total_seconds = t_center + time_to_draw_I

# Part 3: V(t) staircase
K = voltage_gain_K(m, q, W, T_inside, t2)   # V per meter of deflection at the paper
pixel_pitch_m = (1.0 / dpi) * 0.0254        # meters per pixel (1/dpi inches -> meters)
dV_per_pixel = K * pixel_pitch_m            # volts per pixel step

# Build full staircase to span entire 11" line centered about y=0
start_y = -(page_height_in/2.0) * 0.0254    # meters
ys = start_y + pixel_pitch_m * np.arange(N_pixels)  # target deflection for each droplet
Vs = K * ys
ts = t_center + T_inside * np.arange(N_pixels)      # update times (stays constant while drop is in cap)

# ---------------------------
# Pretty printing
# ---------------------------
print("\n=== RESULTS (Parts 1–3) ===")
print(f"Droplet mass:                 {m:.3e} kg")
print(f"T_inside (cap time):          {T_inside*1e6:.2f} µs")
print(f"t2 (exit->paper drift time):  {t2*1e6:.2f} µs")

print("\n[Q1] Time to paper center with V=0")
print(f"  t_center = {Q1_seconds*1e6:.2f} µs  ({Q1_seconds*1e3:.3f} ms)")

print("\n[Q2] Time to draw vertical 'I' at 300 dpi")
print(f"  droplets (pixels):          {N_pixels}")
print(f"  period per droplet:         {period_per_drop*1e6:.2f} µs")
print(f"  total time (incl. transit): {Q2_total_seconds*1e3:.2f} ms")

print("\n[Q3] Staircase voltage V(t)")
print(f"  dV per pixel (300 dpi):     {dV_per_pixel:.2f} V")
print(f"  V range for full 11\":       [{Vs.min():.0f}, {Vs.max():.0f}] V  (≈ ±{max(abs(Vs.min()), abs(Vs.max()))/1000:.0f} kV)")

# ---------------------------
# Plot V(t) staircase
# ---------------------------
plt.figure(figsize=(10, 4))
plt.step(ts, Vs, where="post")
plt.xlabel("Time t (s)")
plt.ylabel("Applied voltage V(t) (V)")
plt.title("Staircase V(t) to draw 11\" vertical line at 300 dpi")
plt.tight_layout()
plt.show()
