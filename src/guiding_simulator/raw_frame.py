from pathlib import Path

import numpy as np

from guiding_simulator import constants as c

RAW_FRAME_PATH = (Path(__file__).resolve().parents[2] / "data" / "raw"
                  / "harps3_cics_tiptilt_cameraa_observation_raw32_20261123T140425.876Z.raw32")


def load_raw_frame(path=RAW_FRAME_PATH):
    """Read a raw32 guide-camera frame (little-endian uint32) into a (YRES, XRES) array."""
    return np.fromfile(path, dtype='<u4').reshape(c.CAMERA_YRES, c.CAMERA_XRES)
