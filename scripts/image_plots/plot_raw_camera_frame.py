from guiding_simulator import save_figs as sf
from guiding_simulator.raw_frame import load_raw_frame
from guiding_simulator.plotting import plot_frame_with_histogram
import matplotlib.pyplot as plt

img = load_raw_frame()

# --- plot figure & save figure -----------------------------------------------------------------------------
# image | colorbar | histogram, with the histogram on the same counts axis as the colorbar

fig, (_) = plot_frame_with_histogram(img, "Raw camera frame")

sf.save_figure(fig, "raw_camera_frame.png")
plt.show()
