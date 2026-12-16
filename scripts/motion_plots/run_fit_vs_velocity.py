"""Star drifting at constant velocity across N averaged acquisitions: how well does the fit recover it?"""

import numpy as np
import matplotlib.pyplot as plt

from guiding_simulator import constants as c
from guiding_simulator import save_figs as sf
from guiding_simulator.fit_gaussian import fit_clipped_gaussian
from guiding_simulator.motion import path_from_velocity, simulate_averaged_frame

# --- simulation settings ----------------------------------------------------------------------------------------
fwhm_arcsec = 1.2                          # true star FWHM in arcseconds
n_acquisitions = 10                        # frames averaged into one image, each c.EXPOSURE_TIME_MS long
velocities_px_s = np.linspace(0, 10, 11)   # constant drift speed along x (px/s)

# --- simulate + fit one averaged image per velocity -------------------------------------------------------------
fit_dx, fit_dy, mean_dx, fit_fwhm, velocities = [], [], [], [], []
for v in velocities_px_s:
    dx_path, dy_path = path_from_velocity(np.full(n_acquisitions, v), np.zeros(n_acquisitions))
    image = simulate_averaged_frame(fwhm_arcsec, dx_path, dy_path)  # noise off
    try:
        fit = fit_clipped_gaussian(image)
    except RuntimeError as err:  # curve_fit failed to converge
        print(f"v = {v:.1f} px/s : fit failed ({err})")
        continue
    velocities.append(v)
    mean_dx.append(dx_path.mean())
    fit_dx.append(fit["x0"] - c.CAMERA_XRES / 2)
    fit_dy.append(fit["y0"] - c.CAMERA_YRES / 2)
    fit_fwhm.append(fit["fwhm_arcsec"])
    print(f"v = {v:.1f} px/s : mean true dx = {mean_dx[-1]:.3f} px, fitted dx = {fit_dx[-1]:.3f} px, "
          f"FWHM = {fit_fwhm[-1]:.3f}\"")

vels, mean_dx, fit_dx = np.array(velocities), np.array(mean_dx), np.array(fit_dx)

# --- plot: centring error and fitted FWHM vs drift speed --------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
ax1.plot(velocities, fit_dx - mean_dx, "o-", label="fitted dx − mean true dx")
ax1.plot(velocities, fit_dy, "s-", label="fitted dy (true 0)")
ax1.axhline(0, color="k", ls="--")
ax1.set_xlabel("Drift speed along x (px/s)")
ax1.set_ylabel("Centring error (px)")
ax1.set_title("Fitted centre vs mean true position")
ax1.legend()

ax2.plot(vels, fit_fwhm, "o-", label="fitted")
ax2.axhline(fwhm_arcsec, color="k", ls="--", label=f"true FWHM = {fwhm_arcsec}\"")
ax2.set_xlabel("Drift speed along x (px/s)")
ax2.set_ylabel("Fitted FWHM (arcsec)")
ax2.set_title("Smear broadening")
ax2.legend()

fig.suptitle(f"{n_acquisitions} × {c.EXPOSURE_TIME_MS} ms acquisitions averaged, FWHM {fwhm_arcsec}\", no noise")
fig.tight_layout()
sf.save_figure(fig, f"fit_vs_velocity_fwhm{fwhm_arcsec:.1f}arcsec_{n_acquisitions}acq.png")
plt.show()
