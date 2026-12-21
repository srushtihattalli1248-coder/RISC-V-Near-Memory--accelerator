
import numpy as np
from scipy.io import loadmat
from pathlib import Path

base = Path(r"C:\RISC-V-vibration\Vibration_dataset")

files = {
    "NORMAL": base / "normal" / "97.mat",
    "FAULTY": base / "faulty" / "105.mat"
}

for label, filepath in files.items():

    print("\n" + "=" * 50)
    print(label, "VIBRATION DATA")
    print("=" * 50)

    if not filepath.exists():
        print("FILE NOT FOUND:", filepath)
        continue

    data = loadmat(filepath)

    for key, value in data.items():

        if key.startswith("__"):
            continue

        arr = np.asarray(value)

        print("\nVariable:", key)
        print("Shape:", arr.shape)
        print("Data type:", arr.dtype)

        if np.issubdtype(arr.dtype, np.number) and arr.size > 0:

            samples = arr.reshape(-1)

            print("Total samples:", samples.size)
            print("First 10 samples:", samples[:10])
            print("Minimum:", np.min(samples))
            print("Maximum:", np.max(samples))

print("\nDATA INSPECTION COMPLETED")
