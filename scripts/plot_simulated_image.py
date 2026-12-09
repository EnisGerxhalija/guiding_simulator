from guiding_simulator.simulate import simulate_frame
import matplotlib.pyplot as plt
from pathlib import Path

from guiding_simulator import constants as c
from guiding_simulator import save_figs as sf
from guiding_simulator.plotting import plot_frame_with_histogram
# choose a star position and FWHM

fwhm_arcsec = 1.2  # FWHM in arcseconds

# ideal frame with the star centred on the fibre hole (switch on photon_noise / read_noise for a noisy frame)
img = simulate_frame(fwhm_arcsec, dx_px=0.0, dy_px=0.0)

fig, (_) = plot_frame_with_histogram(img, "Simulated camera frame")

# --- save figure to outputs/figures -----------------------------------------------------------------------------
sf.save_figure(fig,f"simulated_camera_frame_fwhm{fwhm_arcsec:.1f}arcsec.png")
plt.show()
