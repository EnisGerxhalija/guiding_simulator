import numpy as np
import matplotlib.pyplot as plt

from guiding_simulator.simulate import simulate_frame
from guiding_simulator.fit_gaussian import fit_clipped_gaussian
from guiding_simulator import save_figs as sf
from guiding_simulator.plotting import plot_fwhm_and_offset

# --- simulation settings: one case per figure, no noise ---------------------------------------------------------
# each case: (offset along x in px, true FWHMs in arcsec, fitted-FWHM y-limits, figure title, output file)
cases = [
    (0.0, np.linspace(0.6, 2.0, 20),
     "Star perfectly on centre, no noise, no fibre hole", "no_hole_fit_vs_fwhm_no_noise.png"),
    (1.0, np.linspace(0.3, 2.0, 20),
     "Star offset 1 px from centre, no noise, no fibre hole", "no_hole_fit_vs_fwhm_offset_1px_no_noise.png"),
]

for offset_px, fwhm_arcsecs, suptitle, filename in cases:
    # --- run the simulation + fit for each FWHM -----------------------------------------------------------------
    results = []  # place to store results of each fit
    for fwhm_arcsec in fwhm_arcsecs:
        image = simulate_frame(fwhm_arcsec, dx_px=offset_px, hole_cut=False)  # simulate the star image without a fibre hole
        try:
            fit = fit_clipped_gaussian(image, keep_pixels_inside_hole=True)  # fit a clipped Gaussian to the simulated image
        except RuntimeError as err:  # curve_fit failed to converge
            print(f"FWHM {fwhm_arcsec:.2f}\" : fit failed ({err})")
            continue
        fit["true_fwhm_arcsec"] = fwhm_arcsec
        results.append(fit)

    # --- plot fitted FWHM and recovered offset vs true FWHM, with the CICS ring centroid overlaid ----------------
    fig, _ = plot_fwhm_and_offset(results, true_dx_px=offset_px, fwhm_ylim=(0, 2.1), suptitle=suptitle,
                                  show_fibre=False)
    sf.save_figure(fig, filename)

plt.show()
