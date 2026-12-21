
import numpy as np
from scipy.io import loadmat
from pathlib import Path

# Project folders
BASE = Path(r"C:\RISC-V-vibration")
DATA = BASE / "Vibration_dataset"
OUT = BASE / "python" / "generated"

OUT.mkdir(parents=True, exist_ok=True)

# Fixed-point Q1.14
SCALE = 16384
NUM_SAMPLES = 256

datasets = {
    "normal": DATA / "normal" / "97.mat",
    "fault": DATA / "faulty" / "105.mat"
}

def find_drive_end_signal(filepath):
    data = loadmat(filepath)

    # Find the actual drive-end vibration variable
    keys = [k for k in data if k.endswith("_DE_time")]

    if len(keys) != 1:
        raise ValueError(
            f"Expected one DE signal in {filepath.name}, found: {keys}"
        )

    signal = np.asarray(data[keys[0]], dtype=np.float64).reshape(-1)

    if len(signal) < NUM_SAMPLES:
        raise ValueError("Not enough vibration samples")

    return keys[0], signal

def save_mem(filename, values):
    with open(filename, "w") as f:
        for value in values:
            # 16-bit two's-complement hexadecimal
            f.write(f"{int(value) & 0xFFFF:04X}\n")

for label, filepath in datasets.items():

    print("\nProcessing:", label)

    if not filepath.exists():
        raise FileNotFoundError(filepath)

    variable, signal = find_drive_end_signal(filepath)

    # Select first 256 consecutive real samples
    samples = signal[:NUM_SAMPLES]

    # Convert to signed Q1.14
    fixed = np.rint(samples * SCALE).astype(np.int64)

    if np.any(fixed < -32768) or np.any(fixed > 32767):
        raise ValueError("Q1.14 overflow detected")

    # Software reference calculations
    rms = np.sqrt(np.mean(samples ** 2))
    peak = np.max(np.abs(samples))

    # Save BRAM initialization file
    mem_file = OUT / f"{label}_samples.mem"
    save_mem(mem_file, fixed)

    # Save original samples for reference
    csv_file = OUT / f"{label}_samples.csv"
    np.savetxt(csv_file, samples, delimiter=",")

    print("Variable:", variable)
    print("Total available samples:", len(signal))
    print("Extracted samples:", len(samples))
    print("RMS:", rms)
    print("Peak amplitude:", peak)
    print("BRAM file:", mem_file)
    print("CSV file:", csv_file)

print("\nVIBRATION EXTRACTION COMPLETED")
