import numpy as np
import matplotlib.pyplot as plt

from guiding_simulator import save_figs as sf

fwhm = 1.2
fig, axes = plt.subplots(1, 3, figsize=(16, 4), sharey=True)
gain_factor = [0.4, 0.6, 0.8]  # (1.0 = full correction, 0.5 = half correction, etc.)

for gain in gain_factor:
    for ax, name in zip(axes, ["simple", "weighted", "modified"]):
        data = np.genfromtxt(f"outputs/csv/{name}_correction_gain{gain}.csv", delimiter=",", names=True)
        data = data[np.isclose(data["true_fwhm_arcsec"], fwhm)]

        for start_dx in np.unique(data["start_dx_px"]):
            rows = data[data["start_dx_px"] == start_dx]
            ax.plot(rows["correction"], rows["dx_px"], "o-", label=start_dx)

        ax.axhline(0, color="grey", lw=1)
        ax.set_title(f"{name} centre of mass (gain={gain})")
        ax.set_xlabel("correction number")

    axes[0].set_ylabel("true dx (px)")
    fig.suptitle(f"FWHM = {fwhm}\"")
    sf.save_figure(fig, f"compare_corrections_gain{gain}.png")
    plt.show()