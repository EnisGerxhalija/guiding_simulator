import numpy as np
import matplotlib.pyplot as plt

from guiding_simulator import save_figs as sf

# read the CSV: data["column_name"] gives that column as an array
data = np.genfromtxt("outputs/csv/compare_fitting_offsets.csv", delimiter=",", names=True)

fwhms = np.unique(data["true_fwhm_arcsec"])

ncols = 2
nrows = int(np.ceil(len(fwhms) / ncols))
fig, axes = plt.subplots(nrows, ncols, figsize=(9, 3.2 * nrows), sharex=True, sharey=True,
                         layout="constrained")
axes = axes.flatten()

for ax, fwhm in zip(axes, fwhms):
    rows = data[data["true_fwhm_arcsec"] == fwhm]   # only the rows for this FWHM

    ax.plot(rows["true_dx_px"], rows["true_dx_px"], color="grey", lw=3, alpha=0.5, label="true")  # wide so it shows under the fit
    ax.plot(rows["true_dx_px"], rows["cics_dx_px"], "o-", ms=3, label="CICS")
    ax.plot(rows["true_dx_px"], rows["modified_cics_dx_px"], "^-", ms=3, label="modified CICS")
    ax.plot(rows["true_dx_px"], rows["fit_dx_px"], "s-", ms=3, label="Gaussian fit")
    ax.set_title(f"FWHM = {fwhm:.2f}\"")
    ax.grid(alpha=0.3)

for ax in axes[len(fwhms):]:   # hide unused panels
    ax.set_visible(False)
for ax in axes[::ncols]:
    ax.set_ylabel("recovered dx (px)")
for ax in axes[len(fwhms) - ncols:len(fwhms)]:
    ax.set_xlabel("true dx (px)")
    ax.xaxis.set_tick_params(labelbottom=True)   # bottom panel of each column keeps its x ticks

fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncol=4, frameon=False)
fig.suptitle("Recovered vs true offset: CICS, modified CICS and Gaussian fit")
sf.save_figure(fig, "offset_per_fwhm_per_algorithm.png")
plt.show()
