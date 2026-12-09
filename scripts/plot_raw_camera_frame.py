import numpy as np
from pathlib import Path
from guiding_simulator import save_figs as sf
from guiding_simulator.plotting import plot_frame_with_histogram
import matplotlib.pyplot as plt

path = '/Users/enisgerxhaljia/PythonProjects/guiding_simulator/data/raw/harps3_cics_tiptilt_cameraa_observation_raw32_20261123T140425.876Z.raw32'
img = np.fromfile(path, dtype='<u4').reshape(1024, 1280)

# --- plot figure & save figure -----------------------------------------------------------------------------
# image | colorbar | histogram, with the histogram on the same counts axis as the colorbar

fig, (_) = plot_frame_with_histogram(img, "Raw camera frame")

sf.save_figure(fig, "raw_camera_frame.png")
plt.show()
