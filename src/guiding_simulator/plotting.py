"""Reusable plotting helpers for the guiding simulator.

Each function draws a figure and returns (fig, axes). Saving and showing are left
to the caller, e.g.

    fig, _ = plot_frame_with_histogram(img, "Raw camera frame")
    sf.save_figure(fig, "raw_camera_frame.png")
    plt.show()
"""
import numpy as np
import matplotlib.pyplot as plt

from guiding_simulator import constants as c


# --- camera frames ----------------------------------------------------------------------------------------------
def plot_frame_with_histogram(image, title, origin=None, cmap="gray", bins=100, figsize=(12, 5)):
    """Image | colorbar | pixel histogram, with the histogram sharing the colorbar's counts axis.

    Used by plot_raw_camera_frame.py (origin=None) and plot_simulated_guide_image.py (origin="lower").
    """
    fig, (ax_img, ax_cb, ax_hist) = plt.subplots(1, 3, figsize=figsize, width_ratios=[10, 0.4, 3],
                                                 layout='constrained')

    im = ax_img.imshow(image, origin=origin, cmap=cmap)
    ax_img.set_title(title)
    fig.colorbar(im, cax=ax_cb)

    ax_hist.hist(np.ravel(image), bins=bins, orientation='horizontal')
    ax_hist.set_xscale('log')
    ax_hist.set_ylim(im.get_clim())
    ax_hist.set_xlabel("Number of pixels")
    ax_hist.tick_params(axis='y', labelleft=False)  # counts already shown on the colorbar
    ax_hist.set_title("Pixel value histogram")
    return fig, (ax_img, ax_cb, ax_hist)


def plot_fit_on_frame(image, fit, centre_x, centre_y, half_width=c.DEFAULT_SEARCH_RADIUS_PX,
                      ax=None, color="orange", title=None):
    """Show a frame zoomed on (centre_x, centre_y) with the fitted star centre and FWHM circle overlaid.

    `fit` is the dict returned by fit_clipped_gaussian.
    """
    if ax is None:
        fig, ax = plt.subplots(1, 1, figsize=(6, 5))
    else:
        fig = ax.figure

    fwhm_px = fit["fwhm_arcsec"] / c.ARCSEC_PER_PX
    ax.imshow(image, cmap="gray")
    ax.add_patch(plt.Circle((fit["x0"], fit["y0"]), fwhm_px / 2, fill=False, color=color,
                            label="star apparent FWHM"))
    ax.plot(fit["x0"], fit["y0"], "+", ms=10, color=color, label="star apparent centre")
    ax.set_xlim(centre_x - half_width, centre_x + half_width)
    ax.set_ylim(centre_y + half_width, centre_y - half_width)
    if title is None:
        title = (f"2D Gaussian fit: FWHM = {fit['fwhm_arcsec']:.2f}\", "
                 f"offset = {fit['offset_arcsec']:.3f}\"")
    ax.set_title(title)
    ax.legend()
    return fig, ax


# --- fit results vs true FWHM -----------------------------------------------------------------------------------
def mark_fibre_fwhm(ax):
    """Add the fibre hole size as a text-only legend entry (no line drawn, axis limits unchanged)."""
    ax.plot([], [], " ", label=f"fibre hole FWHM = {c.FIBER_FWHM_PX:g} px ({c.FIBER_FWHM_ARCSEC:.2f}\")")
    return ax


def plot_fwhm_comparison(ax, true_fwhm, fit_fwhm, label="fitted", fmt="o-", one_to_one=True,
                         title="Fitted vs true FWHM", ylim=None, show_fibre=True, **plot_kwargs):
    """Fitted FWHM vs true FWHM on an existing axis, optionally with the 1:1 line.

    Call repeatedly on the same axis (one_to_one=False after the first) to overlay several curves.
    """
    ax.plot(true_fwhm, fit_fwhm, fmt, label=label, **plot_kwargs)
    if one_to_one:
        ax.plot(true_fwhm, true_fwhm, "k--", label="1:1")
    if show_fibre:
        mark_fibre_fwhm(ax)
    ax.set_xlabel("True FWHM (arcsec)")
    ax.set_ylabel("Fitted FWHM (arcsec)")
    if title:
        ax.set_title(title)
    if ylim is not None:
        ax.set_ylim(*ylim)
    return ax


def plot_offset_recovery(ax, true_fwhm, dx_px, true_dx_px, dy_px=None, dx_label="fitted dx",
                         title="Recovered star offset", show_fibre=True, margin_px=2.0, **plot_kwargs):
    """Recovered offset (px) vs true FWHM with reference lines for the true dx (and dy = 0 if dy given).

    The y-axis shows margin_px pixels either side of the true offsets (0 and true_dx_px), so wild
    failed fits don't squash the plot. Set margin_px=None to autoscale instead.
    """
    ax.plot(true_fwhm, dx_px, "o-", label=dx_label, **plot_kwargs)
    if dy_px is not None:
        ax.plot(true_fwhm, dy_px, "s-", label="fitted dy", **plot_kwargs)
    ax.axhline(true_dx_px, color="k", ls="--", label=f"true dx = {true_dx_px:g} px")
    if dy_px is not None:
        ax.axhline(0, color="grey", ls=":", label="true dy = 0 px")
    if show_fibre:
        mark_fibre_fwhm(ax)
    ax.set_xlabel("True FWHM (arcsec)")
    ax.set_ylabel("Fitted offset (px)")
    if margin_px is not None:
        ax.set_ylim(min(0, true_dx_px) - margin_px, max(0, true_dx_px) + margin_px)
    if title:
        ax.set_title(title)
    return ax


def fit_results_to_arrays(results):
    """Turn the list of fit dicts from a FWHM sweep into arrays: true_fwhm, fit_fwhm, dx_px, dy_px, offset_arcsec."""
    true_fwhm = np.array([r["true_fwhm_arcsec"] for r in results])
    fit_fwhm = np.array([r["fwhm_arcsec"] for r in results])
    dx_px = np.array([r["dx_arcsec"] for r in results]) / c.ARCSEC_PER_PX
    dy_px = np.array([r["dy_arcsec"] for r in results]) / c.ARCSEC_PER_PX
    offset = np.array([r["offset_arcsec"] for r in results])
    return true_fwhm, fit_fwhm, dx_px, dy_px, offset


def plot_snr(ax, true_fwhm, snr, title="SNR of light used in the fit"):
    """SNR vs true FWHM on an existing axis (log y-axis)."""
    ax.plot(true_fwhm, snr, "o-", color="purple")
    ax.set_yscale("log")
    ax.set_xlabel("True FWHM (arcsec)")
    ax.set_ylabel("SNR")
    ax.grid(True, which="both", alpha=0.3)
    if title:
        ax.set_title(title)
    return ax


def plot_fwhm_and_offset(results, true_dx_px, suptitle=None, figsize=None, fwhm_ylim=None,
                         offset_margin_px=2.0, snr=None, snr_fwhm=None):
    """Figure from a FWHM sweep: fitted vs true FWHM, recovered dx/dy, and optionally SNR vs FWHM.

    snr, snr_fwhm: SNR values and the true FWHMs they belong to. If given, a third panel is added.
    """
    true_fwhm, fit_fwhm, dx_px, dy_px, _ = fit_results_to_arrays(results)
    n_panels = 2 if snr is None else 3
    fig, axes = plt.subplots(1, n_panels, figsize=figsize or (6 * n_panels, 4))
    ax1, ax2 = axes[0], axes[1]
    plot_fwhm_comparison(ax1, true_fwhm, fit_fwhm, ylim=fwhm_ylim)
    ax1.legend()
    plot_offset_recovery(ax2, true_fwhm, dx_px, true_dx_px, dy_px=dy_px, margin_px=offset_margin_px)
    ax2.legend()
    if snr is not None:
        plot_snr(axes[2], snr_fwhm if snr_fwhm is not None else true_fwhm, snr)
    if suptitle:
        fig.suptitle(suptitle)
    fig.tight_layout()
    return fig, axes


def overlay_cics_offset(ax, cics_results, verbose=True):
    """Overlay the CICS ring-centroid dx/dy on an offset panel, to compare with the curve fit.

    cics_results: list of (true FWHM in arcsec, dx px, dy px), one per simulated frame.
    """
    cics_fwhm, cics_dx, cics_dy = np.array(cics_results).T
    ax.plot(cics_fwhm, cics_dx, "s--", mfc="none", label="CICS dx")
    ax.plot(cics_fwhm, cics_dy, "^--", mfc="none", label="CICS dy")
    ax.legend()
    if verbose:
        for fwhm, dx, dy in cics_results:
            print(f"FWHM {fwhm:.2f}\" : CICS dx = {dx:+.4f} px, dy = {dy:+.4f} px")


def overlay_cics_on_frame(ax, hole_x, hole_y, cics_dx, cics_dy, color="cyan"):
    """Mark the CICS ring centroid (hole centre + dx, dy) on a frame plotted by plot_fit_on_frame."""
    ax.plot(hole_x + cics_dx, hole_y + cics_dy, "x", ms=10, color=color, label="CICS centroid")
    ax.legend()
    print(f"CICS: dx = {cics_dx:+.4f} px, dy = {cics_dy:+.4f} px")
