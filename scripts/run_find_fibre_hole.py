from guiding_simulator.fit_gaussian import find_fibre_hole
from guiding_simulator.raw_frame import load_raw_frame

img = load_raw_frame()

hole_x, hole_y, radius = find_fibre_hole(img) # find the fibre hole in the image using gaussian fitting.
print(f"Fibre hole found at pixel coordinates: x={hole_x:.2f}, y={hole_y:.2f}")
print(f"Fibre hole radius: {radius:.2f} pixels")