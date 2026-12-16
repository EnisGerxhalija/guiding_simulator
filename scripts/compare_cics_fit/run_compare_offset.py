"""For each (FWHM, offset) image, estimate the star offset with both the CICS ring
centroid and the clipped-Gaussian fit, and save the results for later comparison."""

import numpy as np

from guiding_simulator import constants as c
from guiding_simulator.simulate import simulate_frame
from guiding_simulator.fit_gaussian import fit_clipped_gaussian
from guiding_simulator.cics_centroid import cics_ring_centroid, modified_cics_ring_centroid
from guiding_simulator import save_figs as sf

fwhm_arcsecs = np.linspace(0.6, 1.2, 7)     # true star FWHMs in arcseconds
dx_px = np.linspace(0.0, 60.0, 17)          # star offset from fibre centre along x (pixels)

results = []  # one row per image: true offset, CICS offset, fit offset

for fwhm in fwhm_arcsecs:
    for dx in dx_px:

        # simulate: switch on only the noise sources for this case
        image = simulate_frame(fwhm, dx_px=dx,
                               photon_noise=False, read_noise=False,
                               bias_adu=0.0)

        row = {"true_fwhm_arcsec": fwhm, "true_dx_px": dx, "true_dy_px": 0.0}

        # CICS ring centroid (pixels)
        cics_dx, cics_dy = cics_ring_centroid(image)
        modified_cics_dx, modified_cics_dy = modified_cics_ring_centroid(image)
        row["cics_dx_px"] = cics_dx
        row["cics_dy_px"] = cics_dy
        row["modified_cics_dx_px"] = modified_cics_dx
        row["modified_cics_dy_px"] = modified_cics_dy

        # clipped Gaussian fit (pixels)
        try:
            fit = fit_clipped_gaussian(image)
            row["fit_dx_px"] = fit["x0"] - c.CAMERA_XRES / 2
            row["fit_dy_px"] = fit["y0"] - c.CAMERA_YRES / 2
            row["fit_dx_err_px"] = fit["x0_err"]
            row["fit_dy_err_px"] = fit["y0_err"]
            row["fit_fwhm_arcsec"] = fit["fwhm_arcsec"]
        except RuntimeError as err:  # curve_fit failed to converge
            print(f"FWHM {fwhm:.2f}\", dx {dx:.1f}px: fit failed ({err})")
            for key in ("fit_dx_px", "fit_dy_px", "fit_dx_err_px", "fit_dy_err_px", "fit_fwhm_arcsec"):
                row[key] = np.nan

        results.append(row)

sf.save_csv(results, "compare_fitting_offsets.csv")  # save for later comparison
