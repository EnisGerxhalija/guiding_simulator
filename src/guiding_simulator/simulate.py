from guiding_simulator import constants as c
import numpy as np 

rng = np.random.default_rng(seed=42)             # fixed seed so results are reproducible

def fwhm_arcsec_to_sigma_px(fwhm_arcsec):
    """Convert a seeing FWHM in arcseconds to a Gaussian sigma in pixels."""
    fwhm_px = fwhm_arcsec / c.ARCSEC_PER_PX
    sigma_px = fwhm_px / c.FWHM_PER_SIGMA
    return sigma_px

def calculate_star_peak(fwhm_arcsec, total_electrons=c.STAR_ELECTRONS):
    """Peak electrons per pixel of a round Gaussian star holding `total_electrons` in total."""
    sigma_px = fwhm_arcsec_to_sigma_px(fwhm_arcsec)
    return total_electrons / (2 * np.pi * sigma_px**2)


def make_gaussian_star(x0, y0, fwhm_arcsec, total_electrons=c.STAR_ELECTRONS):
    """Return the expected electrons per pixel for one round Gaussian star centred on (x0, y0)."""
    sigma = fwhm_arcsec_to_sigma_px(fwhm_arcsec)
    y, x = np.indices((c.CAMERA_YRES, c.CAMERA_XRES)) # grid of pixel coordinates (row index, column index)
    r_squared = (x - x0) ** 2 + (y - y0) ** 2 # squared distance from the centre of the star
    return calculate_star_peak(fwhm_arcsec, total_electrons) * np.exp(-r_squared / (2 * sigma**2))


def cut_fibre_hole(light, centre_hole_x = c.CAMERA_XRES/2, centre_hole_y = c.CAMERA_YRES/2, radius=c.DEFAULT_FIBER_RADIUS_PX):
    """Return a copy of the light with everything inside the fibre hole removed.
    
    parameters:
    - light: 2D numpy array representing the light intensity.
    - centre_hole_x, centre_hole_y: The center of the fibre hole in pixel coordinates.
    - radius: The radius of the fibre hole in pixels (default is DEFAULT_FIBER_RADIUS_PX).
    returns:
    - A 2D numpy array representing the light with the fibre hole removed.
    """
    y, x = np.indices(light.shape) # create a grid of pixel coordinates (first row index, second column index)
    r = np.sqrt((x - centre_hole_x) ** 2 + (y - centre_hole_y) ** 2) # distance from the centre of the hole
    coverage = np.clip(radius + 0.5 - r, 0, 1) # fraction of each pixel inside the hole (1 inside, 0 outside, ramp at the edge)
    return light * (1 - coverage) # keep only the fraction of light outside the hole


def camera_readout(adu):
    """Final digitisation: cap at the 12-bit maximum, clip negatives, round to whole counts."""
    adu = np.clip(adu, 0, c.CAMERA_MAX_PIXEL_VALUE)
    return np.round(adu).astype(np.uint16)


# --- full simulation pipeline: electrons -> (noise) -> ADU ------------------------------------------------------
def star_electrons_with_hole(fwhm_arcsec, dx_px=0.0, dy_px=0.0, star_electrons=c.STAR_ELECTRONS,
                             hole_x=c.CAMERA_XRES/2, hole_y=c.CAMERA_YRES/2):
    """Expected electrons per pixel: star offset by (dx_px, dy_px) from the hole centre, hole cut out. No noise.
    
    Parameters:
    - fwhm_arcsec: star FWHM in arcseconds.
    - dx_px, dy_px: offset of the star from the fibre hole centre, in pixels.
    - star_electrons: total electrons from the star in one frame, before the hole.
    - hole_x, hole_y: centre of the fibre hole in pixels.
    Returns:
    - A 2D numpy array representing the expected electrons per pixel after cutting out the fibre hole.
    """
    light = make_gaussian_star(hole_x + dx_px, hole_y + dy_px, fwhm_arcsec, total_electrons=star_electrons)
    return cut_fibre_hole(light, hole_x, hole_y)

def electrons_to_adu(electrons):
    """Camera electronics: electrons -> ADU via the gain, then digitise."""
    return camera_readout(electrons / c.GAIN_E_PER_ADU)


def simulate_frame(fwhm_arcsec, dx_px=0.0, dy_px=0.0, star_electrons=c.STAR_ELECTRONS,
                   photon_noise=False, read_noise=False, bias_adu=0.0,
                   hole_x=c.CAMERA_XRES/2, hole_y=c.CAMERA_YRES/2, hole_cut=True):
    """Simulate a raw camera frame in ADU.

    Parameters:
    - fwhm_arcsec: star FWHM in arcseconds.
    - dx_px, dy_px: offset of the star from the fibre hole centre, in pixels.
    - star_electrons: total electrons from the star in one frame, before the hole.
    - photon_noise: replace each pixel by a Poisson draw around its expected electrons.
    - read_noise: add Gaussian read noise of TEMPORAL_DARK_NOISE electrons to every pixel.
    - bias_adu: constant bias added to every pixel (0 = none; use c.BIAS_ADU to add the camera bias).
    - hole_x, hole_y: centre of the fibre hole in pixels.
    With both noise flags off this is the ideal (noiseless) frame.
    """
    if hole_cut:
        electrons = star_electrons_with_hole(fwhm_arcsec, dx_px, dy_px, star_electrons, hole_x, hole_y)
    else:
        electrons = make_gaussian_star(hole_x + dx_px, hole_y + dy_px, fwhm_arcsec, total_electrons=star_electrons)
    
    if photon_noise:
        electrons = rng.poisson(electrons).astype(float)
    if read_noise:
        electrons = electrons + rng.normal(0.0, c.TEMPORAL_DARK_NOISE, electrons.shape)

    if bias_adu != 0.0:
        electrons = electrons + bias_adu * c.GAIN_E_PER_ADU
    return electrons_to_adu(electrons)


def fit_region_snr(fwhm_arcsec, dx_px=0.0, dy_px=0.0, star_electrons=c.STAR_ELECTRONS,
                   photon_noise=True, read_noise=True,
                   hole_x=c.CAMERA_XRES/2, hole_y=c.CAMERA_YRES/2,
                   hole_radius=c.DEFAULT_FIBER_RADIUS_PX, roi_radius=c.DEFAULT_SEARCH_RADIUS_PX):
    """Signal-to-noise of the star light in the pixels the fit uses (the ring around the hole).

    SNR = S / sqrt( N_pix * read_noise^2), where S is the star's electrons in the ring.
    The photon (S) and read-noise terms are only included when that noise source is on.
    Returns inf when no noise is switched on.
    """
    electrons = star_electrons_with_hole(fwhm_arcsec, dx_px, dy_px, star_electrons, hole_x, hole_y)
    y, x = np.indices(electrons.shape)
    r = np.sqrt((x - hole_x) ** 2 + (y - hole_y) ** 2)
    ring = (r > hole_radius + 1) & (r < roi_radius)  # same pixels as fit_clipped_gaussian

    signal = electrons[ring].sum()
    noise_squared = 0.0
    if photon_noise:
        noise_squared += signal
    if read_noise:
        noise_squared += ring.sum() * c.TEMPORAL_DARK_NOISE**2
    return signal / np.sqrt(noise_squared) if noise_squared > 0 else np.inf
