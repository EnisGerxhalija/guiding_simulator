from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

from guiding_simulator import constants as c
from guiding_simulator.fit_gaussian import fit_clipped_gaussian
from guiding_simulator import save_figs as sf

# --- settings -------------------------------------------------
x0, y0 = c.CAMERA_XRES/2, c.CAMERA_YRES/2  # center of the camera sensor
path = '/Users/enisgerxhaljia/Library/CloudStorage/OneDrive-UniversityofCambridge/phd/PythonProjects/guiding_simulator/data/raw/harps3_cics_tiptilt_cameraa_observation_raw32_20261123T140425.876Z.raw32'
img = np.fromfile(path, dtype='<u4').reshape(c.CAMERA_YRES, c.CAMERA_XRES).astype(float)


# --- fit a gaussian to the raw camera frame ---------------------------------------------------------------------
try:
    fit = fit_clipped_gaussian(img, hole_x=x0, hole_y=y0, hole_radius= 15)
except RuntimeError as err:  # curve_fit failed to converge
    raise SystemExit(f"Fit failed ({err})")

print(f"Centre: x = {fit['x0']:.2f} ± {fit['x0_err']:.2f} px, y = {fit['y0']:.2f} ± {fit['y0_err']:.2f} px")
print(f"FWHM:   {fit['fwhm_arcsec']:.3f} arcsec")
print(f"Offset: dx = {fit['dx_arcsec']:.3f}, dy = {fit['dy_arcsec']:.3f}, |r| = {fit['offset_arcsec']:.3f} arcsec")

# --- plot raw frame with fitted centre and FWHM -----------------------------------------------------------------
fwhm_px = fit["fwhm_arcsec"] / c.ARCSEC_PER_PX
fig, ax = plt.subplots(1, 1, figsize=(6, 5))
ax.imshow(img, cmap="gray")
ax.add_patch(plt.Circle((fit["x0"], fit["y0"]), fwhm_px / 2, fill=False, color="r", label="fitted FWHM"))
ax.plot(fit["x0"], fit["y0"], "r+", ms=10, label="fitted centre")
ax.set_xlim(x0 - c.DEFAULT_SEARCH_RADIUS_PX, x0 + c.DEFAULT_SEARCH_RADIUS_PX)
ax.set_ylim(y0 + c.DEFAULT_SEARCH_RADIUS_PX, y0 - c.DEFAULT_SEARCH_RADIUS_PX)
ax.set_title(f"Gaussian fit to raw camera frame: FWHM = {fit['fwhm_arcsec']:.2f}\", offset = {fit['offset_arcsec']:.3f}\"")
ax.legend()
fig.tight_layout()

# --- save figure to outputs/figures -----------------------------------------------------------------------------
sf.save_figure(fig, "fit_raw_camera_frame.png")
plt.show()
