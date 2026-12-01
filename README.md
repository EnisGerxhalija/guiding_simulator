# Guiding Simulator

Analysis and simulation code for tip/tilt guiding simulator

## Set up (once)

Needs Python 3.11 or newer (check with `python3 --version`).

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

`-e` means "editable": changes you make in `src/` work straight away,
without installing again. Run `source .venv/bin/activate` each time you open
a new terminal.

## Run the tests

```bash
python -m pytest
```

## Folders

```text
guiding_simulator/
├── src/guiding_simulator/   # your code; import it with  import guiding_simulator
├── scripts/                 # one script per experiment (see below)
├── tests/                   # tests, run with pytest
├── notebooks/               # exploring and plotting; import your code from src/
├── data/raw/                # original input files (not in git)
├── data/processed/          # files your code makes (not in git)
├── outputs/                 # results and figures (not in git)
├── pyproject.toml           # project name, Python version, libraries
├── LICENSE                  # MIT: others may reuse the code with credit
└── README.md
```

## The package (`src/guiding_simulator/`)

The package simulates a guide-camera image of a star whose centre is hidden
by the fibre hole. It then finds the star's position and width by fitting a
Gaussian to the ring of light left around the hole.

| Module | What it does |
|---|---|
| `constants.py` | Shared numbers: camera resolution (`CAMERA_XRES`, `CAMERA_YRES`), fibre radius in pixels, search radius in pixels. |
| `simulate.py` | Makes images. It converts FWHM in arcsec to sigma in pixels, draws a Gaussian star (`make_gaussian_star`), cuts out the fibre hole (`cut_fibre_hole`) and reads out the camera (`camera_readout`). Two wrappers combine these steps: `simulate_star_with_fibre_hole` gives a clean image and `simulate_noisy_image` adds white noise and bias. |
| `fit_gaussian.py` | `fit_clipped_gaussian` fits a 2D Gaussian (`gaussian_2d`) using only the pixels between the hole edge and the search radius. It returns the star's centre and width. |
| `save_figs.py` | `save_figure` saves a matplotlib figure to `outputs/`. |

Data moves through them in this order: `constants` → `simulate` (image) →
`fit_gaussian` (fit) → `save_figs` (plots).

## Scripts (`scripts/`)

Each script runs one experiment and saves its figures to `outputs/`. Run a
script from the project root, for example:

```bash
python scripts/run_fit_vs_fwhm_centred.py
```

| Script | What it does |
|---|---|
| `plot_simulated_guide_image.py` | Plots a simulated star with the fibre hole cut out. |
| `plot_raw_camera_frame.py` | Plots a real camera frame. |
| `run_fit_vs_fwhm_centred.py` | Star centred on the fibre: varies the true FWHM and plots the fitted FWHM and centroid offset against it. |
| `run_fit_vs_fwhm_offset.py` | Same as above, with the star moved away from the fibre centre. |
| `run_fit_vs_fwhm_noise.py` | Same as above, with white noise and bias added to the image. |
| `run_fit_vs_raw_camera_frame.py` | Runs the clipped-Gaussian fit on a real camera frame. |

## The removed template parts

This is a simplified version of the original project template. The parts
taken out for now (settings and config files, run records, logging, docs,
scripts, changelog, citation file) are saved in git commit `4eb7792`. To get
one back, for example the docs folder:

```bash
git restore --source=4eb7792 -- docs/
```

## License

[MIT](LICENSE)
