import matplotlib.pyplot as plt

from guiding_simulator import constants as c
from guiding_simulator import save_figs as sf
from guiding_simulator.simulate import simulate_frame
from guiding_simulator.plotting import plot_frame_with_histogram


fwhm_arcsec = 1.2  # FWHM in arcseconds
dx_px, dy_px = 0.0, 0.0  # star offset in pixels along x-axis and y-axis

# ideal frame with the star centred on the fibre hole (switch on photon_noise / read_noise for a noisy frame)
img = simulate_frame(fwhm_arcsec, dx_px=dx_px, dy_px=dy_px, photon_noise = True, read_noise = True, bias_adu = c.BIAS_ADU)
fig, (_) = plot_frame_with_histogram(img, f"Simulated camera frame with photon + read noise at offset (dx={dx_px}, dy={dy_px}) and FWHM = {fwhm_arcsec} arcsec")

# --- save figure to outputs/figures -----------------------------------------------------------------------------
sf.save_figure(fig,f"simulated_noisy_camera_frame_fwhm{fwhm_arcsec:.1f}arcsec.png")
plt.show()
