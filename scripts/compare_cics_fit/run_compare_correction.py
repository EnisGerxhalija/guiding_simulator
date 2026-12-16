import numpy as np

from guiding_simulator import save_figs as sf
from guiding_simulator.simulate import simulate_frame
from guiding_simulator.cics_centroid import modified_cics_ring_centroid, simple_centre_of_mass, cics_ring_centroid

fwhm_arcsecs = np.linspace(0.6, 1.2, 7)     # true star FWHMs in arcseconds
dx_px = np.linspace(0.0, 60.0, 13)          # starting star offset from fibre centre along x (pixels)
n_corrections = 7
gain_factors = [0.6, 0.8]  # (1.0 = full correction, 0.5 = half correction, etc.)

methods = {"simple": simple_centre_of_mass, "weighted": cics_ring_centroid,
           "modified": modified_cics_ring_centroid}


for name, centroid in methods.items():
    for gain_factor in gain_factors:
        for name, centroid in methods.items():
                results = []
                for fwhm in fwhm_arcsecs:
                    for start_dx in dx_px:
                        dx = start_dx
                        for n in range(n_corrections):
                            image = simulate_frame(fwhm, dx_px=dx)     # no noise, no bias by default
                            measured_dx, _ = centroid(image)
                            results.append({"true_fwhm_arcsec": fwhm, "start_dx_px": start_dx,
                                            "correction": n, "dx_px": dx})   # offset after n corrections
                            dx = dx - gain_factor * measured_dx

        sf.save_csv(results, f"{name}_correction_gain{gain_factor}.csv")