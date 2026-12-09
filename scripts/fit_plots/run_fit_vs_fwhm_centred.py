from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

from guiding_simulator import constants as c
from guiding_simulator.simulate import simulate_frame
from guiding_simulator.fit_gaussian import fit_clipped_gaussian
from guiding_simulator import save_figs as sf
from guiding_simulator.plotting import plot_fwhm_and_offset, overlay_cics_offset
from guiding_simulator.cics_centroid import cics_ring_centroid

# --- simulation settings for star perfectly on centre of fibre -------------------------------------------------
fwhm_arcsecs = np.linspace(0.6, 2.0, 20)         # true star FWHMs in arcseconds

# --- run the simulation + fit for each FWHM ---------------------------------------------------------------------
results = [] # place to store results of each fit
cics_results = [] # (true FWHM, dx, dy) from the CICS ring centroid, for comparison
for fwhm_arcsec in fwhm_arcsecs:
    image = simulate_frame(fwhm_arcsec, dx_px=0.0) # simulate the star image with a fibre hole
    cics_dx, cics_dy = cics_ring_centroid(image) # CICS estimator on the same image
    cics_results.append((fwhm_arcsec, cics_dx, cics_dy))
    try:
        fit = fit_clipped_gaussian(image) # fit a clipped Gaussian to the simulated image
    except RuntimeError as err:  # curve_fit failed to converge
        print(f"FWHM {fwhm_arcsec:.2f}\" : fit failed ({err})")
        continue
    fit["true_fwhm_arcsec"] = fwhm_arcsec
    results.append(fit)

# --- plot fitted FWHM and centroid offset vs true FWHM ---------------------------------------------------------
fig, _ = plot_fwhm_and_offset(results, true_dx_px=0.0,
                              suptitle="Star perfectly on centre of fibre hole, no noise")

# --- overlay the CICS ring centroid on the offset panel to compare with the curve fit ---------------------------
overlay_cics_offset(fig.axes[1], cics_results)
# --- save figure to outputs/figures -----------------------------------------------------------------------------
sf.save_figure(fig, "fit_vs_fwhm_no_noise.png")
plt.show()
