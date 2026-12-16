import matplotlib.pyplot as plt

from guiding_simulator import constants as c
from guiding_simulator.fit_gaussian import find_fibre_hole, fit_clipped_gaussian
from guiding_simulator import save_figs as sf
from guiding_simulator.plotting import plot_fit_on_frame, overlay_cics_on_frame
from guiding_simulator.cics_centroid import cics_ring_centroid
from guiding_simulator.raw_frame import load_raw_frame
# --- settings -------------------------------------------------
img = load_raw_frame().astype(float)
x0, y0, r0 = find_fibre_hole(img)  # center of the camera sensor

# --- fit a gaussian to the raw camera frame ---------------------------------------------------------------------
try:
    fit = fit_clipped_gaussian(img, hole_x=x0, hole_y=y0, hole_radius= r0, roi_radius=c.DEFAULT_SEARCH_RADIUS_PX)  # fit a clipped Gaussian to the simulated image
except RuntimeError as err:  # curve_fit failed to converge
    raise SystemExit(f"Fit failed ({err})")

print(f"Centre: x = {fit['x0']:.2f} ± {fit['x0_err']:.2f} px, y = {fit['y0']:.2f} ± {fit['y0_err']:.2f} px")
print(f"FWHM:   {fit['fwhm_arcsec']:.3f} arcsec")
print(f"Offset: dx = {fit['dx_arcsec']:.3f}, dy = {fit['dy_arcsec']:.3f}, |r| = {fit['offset_arcsec']:.3f} arcsec")

# --- plot raw frame with fitted centre and FWHM -----------------------------------------------------------------

fig, ax = plot_fit_on_frame(img, fit, centre_x=x0, centre_y=y0)

# --- overlay the CICS ring centroid to compare with the curve fit -----------------------------------------------
cics_dx, cics_dy = cics_ring_centroid(img, hole_x=x0, hole_y=y0, hole_radius=r0)
overlay_cics_on_frame(ax, x0, y0, cics_dx, cics_dy)

# --- save figure to outputs/figures -----------------------------------------------------------------------------
sf.save_figure(fig, "fit_raw_camera_frame.png")
plt.show()
