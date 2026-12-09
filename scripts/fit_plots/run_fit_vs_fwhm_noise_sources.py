import numpy as np
import matplotlib.pyplot as plt

from guiding_simulator import constants as c
from guiding_simulator.simulate import simulate_frame, fit_region_snr
from guiding_simulator.fit_gaussian import fit_clipped_gaussian
from guiding_simulator import save_figs as sf
from guiding_simulator.plotting import plot_fwhm_and_offset

# --- simulation settings ----------------------------------------------------------------------------------------
offset_px = 1.0                              # star offset from fibre centre along x (pixels)
fwhm_arcsecs = np.linspace(0.6, 2.0, 13)     # true star FWHMs in arcseconds

# each case: (name, photon_noise, read_noise)
noise_cases = [
    ("no noise",     False, False),
    ("photon noise", True,  False),
    ("read noise",   False, True),
    ("photon + read noise", True, True),
]

# --- run the noisy simulation + fit, one figure per offset -------------------------------------------------------
for name, photon_noise, read_noise in noise_cases:
    results = []  # place to store results of each fit for this noise case
    for fwhm_arcsec in fwhm_arcsecs:
        # simulate: switch on only the noise sources for this case
        image = simulate_frame(fwhm_arcsec, dx_px=offset_px,
                               photon_noise=photon_noise, read_noise=read_noise,
                               bias_adu=0.0)
        # fit: done separately, knows nothing about how the image was made
        try:
            fit = fit_clipped_gaussian(image)
        except RuntimeError as err:  # curve_fit failed to converge
            print(f"{name}, FWHM {fwhm_arcsec:.2f}\" : fit failed ({err})")
            continue
        fit["true_fwhm_arcsec"] = fwhm_arcsec
        results.append(fit)

    # SNR of the light the fit uses, for this noise case (no SNR panel when there is no noise)
    snr = None
    if photon_noise or read_noise:
        snr = [fit_region_snr(f, dx_px=offset_px, photon_noise=photon_noise, read_noise=read_noise)
               for f in fwhm_arcsecs]

    fig, _ = plot_fwhm_and_offset(results, true_dx_px=offset_px,
                                  suptitle=f"Star offset {offset_px:g} px, {name}",
                                  snr=snr, snr_fwhm=fwhm_arcsecs)
    
    sf.save_figure(fig, f"fit_vs_fwhm_offset_{offset_px:g}px_{name.replace(' ', '_').replace('+', 'and')}.png")

plt.show()