import csv
from pathlib import Path
import pandas as pd

# --- save figure to outputs/figures -----------------------------------------------------------------------------

def save_figure(fig, filename):
    fig_dir = Path(__file__).resolve().parents[2] / "outputs" / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    fig_path = fig_dir / filename
    fig.savefig(fig_path, dpi=200)
    print(f"Saved figure to {fig_path}")

def save_csv(data, filename):
    csv_dir = Path(__file__).resolve().parents[2] / "outputs" / "csv"
    csv_dir.mkdir(parents=True, exist_ok=True)
    csv_path = csv_dir / filename
    pd.DataFrame(data).to_csv(csv_path, index=False)
    print(f"Saved CSV to {csv_path}")
