import serial
import csv
import time
from datetime import datetime

def readserial(comport, baudrate):
    ser = serial.Serial(comport, baudrate, timeout=1)

    log_file = "therm_log_4Day.csv"

    try:
    # Create file and write header
        with open(log_file, "x", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Datetime", "Temperature"])
    except:
        pass

    print("Logging started... Press Ctrl+C to stop.")
    start = time.time()
    time_between_samples = 30
    while True:
        if time.time() - start >= time_between_samples:
            with open(log_file, "a", newline="") as f:
                    writer = csv.writer(f)
                    line = ser.readline().decode("utf-8").strip()

                    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                    writer.writerow([timestamp, line])

                    # Save immediately
                    f.flush()
            print(timestamp, line)
        time.sleep(time_between_samples)

if __name__ == "__main__":
    readserial("COM3", 115200)