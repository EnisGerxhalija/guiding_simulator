import numpy as np
import matplotlib.pyplot as plt

from guiding_simulator import save_figs as sf

# read the CSV: data["column_name"] gives that column as an array
data = np.genfromtxt("data/processed/fit_vs_cics_offsets.csv", delimiter=",", names=True)

fwhms = np.unique(data["true_fwhm_arcsec"])

fig, axes = plt.subplots(4, 2, figsize=(10, 16))
axes = axes.flatten()

for i, fwhm in enumerate(fwhms):
    ax = axes[i]
    rows = data[data["true_fwhm_arcsec"] == fwhm]   # only the rows for this FWHM

    ax.plot(rows["true_dx_px"], rows["true_dx_px"], "k--", label="true")
    ax.plot(rows["true_dx_px"], rows["cics_dx_px"], "o-", label="CICS")
    ax.plot(rows["true_dx_px"], rows["fit_dx_px"], "s-", label="Gaussian fit")
    ax.legend(title=f'FWHM = {fwhm:.2f} arcsec')
    ax.set_xlabel("true dx (px)")
    ax.set_ylabel("recovered dx (px)")
fig.tight_layout()
sf.save_figure(fig, "fit_vs_cics_offset_per_fwhm.png")
plt.show()
