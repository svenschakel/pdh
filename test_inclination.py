import math
import time
import serial

PORT = "/dev/ttyUSB0"  # Sous Windows : ex. "COM3" ; sous Linux : "/dev/ttyUSB0" ou "/dev/ttyACM0"
BAUDRATE = 9600


def compute_inclination_deg(raw_adc: int, s_max: int = 550, s_min: int = 150) -> float:
    s_norm = (raw_adc - s_min) / (s_max - s_min)
    s_norm = max(0.0, min(1.0, s_norm))
    return math.degrees(math.acos(s_norm))


def main():
    with serial.Serial(PORT, BAUDRATE, timeout=1) as ser:
        time.sleep(2)  # Laisse le temps à l'Arduino de redémarrer à l'ouverture du port
        ser.reset_input_buffer()
        print(f"Lecture sur {PORT} à {BAUDRATE} bauds... (Ctrl+C pour arrêter)")

        while True:
            line = ser.readline().decode("utf-8", errors="ignore").strip()
            if not line:
                continue
            try:
                ldr1, ldr2 = (int(v) for v in line.split(","))
            except ValueError:
                print('error')
                print(f"Ligne ignorée (format attendu 'ldr1,ldr2') : {line!r}")
                continue

            angle1 = compute_inclination_deg(ldr1)
            angle2 = compute_inclination_deg(ldr2)
            print(f"LDR1: {ldr1:4d} -> {angle1:5.1f} deg   LDR2: {ldr2:4d} -> {angle2:5.1f} deg")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
