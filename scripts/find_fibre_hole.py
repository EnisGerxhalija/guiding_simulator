import numpy as np
from pathlib import Path
from guiding_simulator import save_figs as sf
import matplotlib.pyplot as plt

from guiding_simulator.fit_gaussian import find_fibre_hole

path = '/Users/enisgerxhaljia/PythonProjects/guiding_simulator/data/raw/harps3_cics_tiptilt_cameraa_observation_raw32_20261123T140425.876Z.raw32'
img = np.fromfile(path, dtype='<u4').reshape(1024, 1280)
hole_x, hole_y = find_fibre_hole(img)
print(f"Fibre hole found at pixel coordinates: x={hole_x:.2f}, y={hole_y:.2f}")