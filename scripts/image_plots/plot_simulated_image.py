from guiding_simulator.simulate import simulate_frame
import matplotlib.pyplot as plt

from guiding_simulator import save_figs as sf
from guiding_simulator.plotting import plot_frame_with_histogram
# choose a star position and FWHM

fwhm_arcsec = 1.2  # FWHM in arcseconds
dx_px, dy_px = 0.0, 0.0  # star offset in pixels along x-axis and y-axis

# ideal frame with the star centred on the fibre hole (switch on photon_noise / read_noise for a noisy frame)
img = simulate_frame(fwhm_arcsec, dx_px=dx_px, dy_px=dy_px)

no_hole_img = simulate_frame(fwhm_arcsec, dx_px=dx_px, dy_px=dy_px, hole_cut=False)

fig, (_) = plot_frame_with_histogram(img, f"Simulated camera frame with offset (dx={dx_px}, dy={dy_px}) and FWHM = {fwhm_arcsec} arcsec")
fig2, (_) = plot_frame_with_histogram(no_hole_img, f"Simulated camera frame without fibre hole and offset (dx={dx_px}, dy={dy_px}) and FWHM = {fwhm_arcsec} arcsec")

# --- save figure to outputs/figures -----------------------------------------------------------------------------
sf.save_figure(fig,f"simulated_camera_frame_fwhm{fwhm_arcsec:.1f}arcsec.png")
sf.save_figure(fig2,f"simulated_camera_frame_no_hole_fwhm{fwhm_arcsec:.1f}arcsec.png")

plt.show()
