"""The star estimator the HARPS3 guiding software (CICS) uses when the star sits on the fibre.

Simplified from camera_image::get_center_of_mass ("ring mode") in
harps3-cics/libimageprocessing/src/camera_image.cpp.
"""

import numpy as np

from guiding_simulator import constants as c


def cics_ring_centroid(image, hole_x=c.CAMERA_XRES / 2, hole_y=c.CAMERA_YRES / 2,
                       hole_radius=c.DEFAULT_FIBER_RADIUS_PX, roi_radius=c.DEFAULT_SEARCH_RADIUS_PX,
                       ):
    """Return (dx, dy) in pixels: the error signal CICS steers the tip/tilt mirror with.

    It is the balance point of the ring of light around the hole. It is 0 when the
    star is centred, and points the way the star is off. It is not the true offset.
    """
    # Step 1: position of every pixel relative to the hole centre
    y, x = np.indices(image.shape)
    xp = x - hole_x
    yp = y - hole_y
    r_squared = xp**2 + yp**2

    # Step 2: keep the ring: outside the hole, inside the search circle
    ring = (r_squared > hole_radius**2) & (r_squared < roi_radius**2)
    light = image[ring].astype(float)

    # Step 3: pixels near the hole edge count less (0 at the edge, close to 1 far out)
    weight = 1 - hole_radius**2 / r_squared[ring]

    # Step 4: balance point = sum(light x weight x position) / sum(light)
    total_light = np.sum(light)
    dx = np.sum(light * weight * xp[ring]) / total_light
    dy = np.sum(light * weight * yp[ring]) / total_light
    return dx, dy

def modified_cics_ring_centroid(image, hole_x=c.CAMERA_XRES / 2, hole_y=c.CAMERA_YRES / 2,
                       hole_radius=c.DEFAULT_FIBER_RADIUS_PX, roi_radius=c.DEFAULT_SEARCH_RADIUS_PX,
                       ):
    # Step 1: position of every pixel relative to the hole centre
    y, x = np.indices(image.shape)
    xp = x - hole_x
    yp = y - hole_y
    r_squared = xp**2 + yp**2

    # Step 2: keep the ring: outside the hole, inside the search circle
    ring = (r_squared > hole_radius**2) & (r_squared < roi_radius**2)
    light = image[ring].astype(float)

    # Step 3: for pixel < 1 apply modified weight function, else simple center of mass.
    weight = np.where(r_squared[ring] < (hole_radius + 1)**2, 1 - hole_radius**2 / r_squared[ring], 1)
    total_light = np.sum(light)

    # Step 4: balance point = sum(light x weight x position) / sum(light)
    dx = np.sum(light * weight * xp[ring]) / total_light
    dy = np.sum(light * weight * yp[ring]) / total_light
    return dx, dy

def simple_centre_of_mass(image, hole_x=c.CAMERA_XRES / 2, hole_y=c.CAMERA_YRES / 2,
                      hole_radius=c.DEFAULT_FIBER_RADIUS_PX, roi_radius=c.DEFAULT_SEARCH_RADIUS_PX):
    """Return (dx, dy) in pixels: the balance point of the light around the fibre hole.

    It is 0 when the star is centred, and points the way the star is off. It is not the true offset.
    """
    # Step 1: position of every pixel relative to the hole centre
    y, x = np.indices(image.shape)
    xp = x - hole_x
    yp = y - hole_y
    r_squared = xp**2 + yp**2

    # Step 2: keep the ring: outside the hole, inside the search circle
    ring = (r_squared > hole_radius**2) & (r_squared < roi_radius**2)
    light = image[ring].astype(float)

    # Step 3: balance point = sum(light x position) / sum(light)
    total_light = np.sum(light)
    dx = np.sum(light * xp[ring]) / total_light
    dy = np.sum(light * yp[ring]) / total_light
    return dx, dy
