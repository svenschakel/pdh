"""
Calibration of s_min / s_max for the 12 LDRs of the sun sensor.

Expected Arduino serial output: one line per sample, 12 comma-separated
ADC values (0..1023), in LDR order 0..11, e.g.  "512,498,530,...,601"
LDRs 0-2 = face 1, 3-5 = face 2, 6-8 = face 3, 9-11 = face 4.

Outputs (shape 4 x 3, same layout as ldr_readings in the main code):
    s_min.csv, s_max.csv

Requires:  pip install pyserial numpy
"""

import time
import numpy as np
import serial

# ---------------- Settings (HAVE TO EDIT... IDK WHAT TO PUT HERE) ----------------

PORT = "COM3"          # e.g. "COM3" on Windows, "/dev/ttyACM0" on Linux, "/dev/cu.usbmodem..." on Mac
BAUD = 9600            # must match Serial.begin(...) in the Arduino code
N_SAMPLES = 200        # samples averaged per measurement
N_FACES = 4
LDR_PER_FACE = 3
N_LDR = N_FACES * LDR_PER_FACE
# --------------------------------------------------------
# Here the code is reading the lines from arduino
def read_samples(ser, n):
    """Read n valid lines from the Arduino. Returns an array of shape (n, 12)."""
    ser.reset_input_buffer()  # throw away old data
    rows = []
    empty_count = 0
    while len(rows) < n:
        line = ser.readline().decode(errors="ignore").strip()
        if not line:
            empty_count += 1
            if empty_count > 20:
                raise RuntimeError("No data from the Arduino. Check PORT, BAUD and the sketch.")
            continue
        parts = line.split(",")
        if len(parts) != N_LDR:
            continue  # incomplete or garbled line, skip it
        try:
            rows.append([float(p) for p in parts])
        except ValueError:
            continue
    return np.array(rows)

#Here the samples are being averaged

def measure(ser, n=N_SAMPLES):
    """Average n samples. Returns (mean per LDR, std per LDR), each of shape (12,)."""
    data = read_samples(ser, n)
    return data.mean(axis=0), data.std(axis=0)

#DARK MEASUREMENT and then measurement per face

def main():
    ser = serial.Serial(PORT, BAUD, timeout=2)
    time.sleep(2)  # the Arduino resets when the port opens; give it time to start

    # ---------- Step 1: s_min (all dark) ----------
    input("\nSTEP 1: Put the box in complete darkness (cover it fully).\n"
          "Press Enter to measure s_min...")
    s_min_flat, s_min_std = measure(ser)
    print("s_min measured.")

    # ---------- Step 2: s_max (one face at a time) ----------
    s_max_flat = np.zeros(N_LDR)
    for face in range(N_FACES):
        first = face * LDR_PER_FACE
        last = first + LDR_PER_FACE  # exclusive
        input(f"\nSTEP 2.{face + 1}: Shine the light STRAIGHT onto face {face + 1} "
              f"(perpendicular, at the distance you will really use).\n"
              f"Keep the other faces as dark as possible.\n"
              f"Press Enter to measure s_max of LDRs {first} to {last - 1}...")
        mean, _ = measure(ser)
        s_max_flat[first:last] = mean[first:last]  # keep only this face's LDRs
        print(f"Face {face + 1}: s_max = {np.round(mean[first:last], 1)}")

    ser.close()

    # ---------- Sanity checks: saturation, small range, noise ----------
    print("\n--- Checks ---")
    ok = True
    for i in range(N_LDR):
        if s_max_flat[i] >= 1020:
            print(f"WARNING: LDR {i} is saturated (s_max = {s_max_flat[i]:.0f}). "
                  f"Use a smaller fixed resistor or dimmer light.")
            ok = False
        if s_max_flat[i] - s_min_flat[i] < 100:
            print(f"WARNING: LDR {i} has a small range ({s_max_flat[i] - s_min_flat[i]:.0f}). "
                  f"Check wiring, light position or resistor value.")
            ok = False
        if s_min_std[i] > 10:
            print(f"WARNING: LDR {i} is noisy in the dark (std = {s_min_std[i]:.1f}). "
                  f"Is the box really dark?")
            ok = False
    if ok:
        print("All checks passed.")

    # ---------- Save in the (4, 3) layout used by the main code ----------
    s_min = s_min_flat.reshape(N_FACES, LDR_PER_FACE)
    s_max = s_max_flat.reshape(N_FACES, LDR_PER_FACE)
    np.savetxt("s_min.csv", s_min, delimiter=",", fmt="%.1f")
    np.savetxt("s_max.csv", s_max, delimiter=",", fmt="%.1f")

    print("\ns_min (4 x 3):\n", np.round(s_min, 1))
    print("\ns_max (4 x 3):\n", np.round(s_max, 1))
    print("\nSaved s_min.csv and s_max.csv")


if __name__ == "__main__":
    main()
