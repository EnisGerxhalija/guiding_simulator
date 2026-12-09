from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

from guiding_simulator import constants as c
from guiding_simulator.simulate import simulate_frame
from guiding_simulator.fit_gaussian import fit_clipped_gaussian
from guiding_simulator import save_figs as sf
from guiding_simulator.plotting import plot_fwhm_and_offset

# --- simulation settings for star offset from centre of fibre ---------------------------------------------------
offset_px = 1.0  # offset of the star from the fibre centre, in pixels (along x)
fwhm_arcsecs = np.linspace(0.3, 2.0, 20)  # true star FWHMs in arcseconds

# --- run the simulation + fit for each FWHM ---------------------------------------------------------------------
results = []
for fwhm_arcsec in fwhm_arcsecs:
    image = simulate_frame(fwhm_arcsec, dx_px=offset_px)  # simulate the star image with a fibre hole
    try:
        fit = fit_clipped_gaussian(image)
    except RuntimeError as err:  # curve_fit failed to converge
        print(f"FWHM {fwhm_arcsec:.2f}\" : fit failed ({err})")
        continue
    fit["true_fwhm_arcsec"] = fwhm_arcsec
    results.append(fit)

# --- plot fitted FWHM and recovered offset vs true FWHM ---------------------------------------------------------
fig, _ = plot_fwhm_and_offset(results, true_dx_px=offset_px, fwhm_ylim=(0, 2.1), 
                              suptitle=f"Star offset {offset_px:g} px from centre of fibre hole, no noise")

# --- save figure to outputs/figures -----------------------------------------------------------------------------
sf.save_figure(fig, f"fit_vs_fwhm_offset_{offset_px:g}px_no_noise.png")
plt.show()
