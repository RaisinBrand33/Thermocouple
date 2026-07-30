import sys
import select
import math
import csv
import time
from datetime import datetime
import serial
import argparse
import json
import msvcrt

# ==========================================================
# Default desired line rate
# ==========================================================
DEFAULT_RATE_GBPS = 4.250

# ==========================================================
# Patterns
# ==========================================================
pattLowPow = 'LOW_POW'
pattPRBS7  = 'PRBS7'
pattPRBS9  = 'PRBS9'
pattPRBS11 = 'PRBS11'
pattPRBS15 = 'PRBS15'
pattPRBS23 = 'PRBS23'
pattPRBS31 = 'PRBS31'
pattPRBS58 = 'PRBS58'
pattPRBS63 = 'PRBS63'
pattLoopBk = 'LOOPBACK'


class EyeBERT_MicroX(object):

    _bertPatterns = {
        pattLowPow: "0",
        pattPRBS7: "7",
        pattPRBS9: "9",
        pattPRBS11: "1",
        pattPRBS15: "5",
        pattPRBS23: "2",
        pattPRBS31: "3",
        pattPRBS58: "8",
        pattPRBS63: "6",
        pattLoopBk: "L",
    }

    def __init__(self, port, datarate=None, pattern=None):
        self.serPort = port
        self._ser = self._open()

        self.timeStart = datetime.now()
        self._prevBitCount = -1

        self.getTesterInfo()

        # Default to 4.250 Gbps if no rate supplied
        if datarate is None:
            datarate = DEFAULT_RATE_GBPS

        self.setDataRate(datarate)

        if pattern is not None:
            self.setPattern(pattern)

        self.resetStats()

    # ======================================================
    # Serial Port
    # ======================================================
    def _open(self):
        ser = serial.Serial(
            port=self.serPort,
            baudrate=500000,
            timeout=1
        )

        if not ser.isOpen():
            print("Cannot open serial port:", self.serPort)
            sys.exit(-1)

        ser.flushInput()
        ser.flushOutput()

        while ser.inWaiting():
            ser.read()

        return ser

    def Close(self):
        self._ser.close()

    # ======================================================
    # Low-level IO
    # ======================================================
    def _write(self, cmd):
        while self._ser.inWaiting():
            self._ser.read()

        cmd = cmd.replace("=", " ")
        self._ser.write((cmd + "\r\n").encode())
        time.sleep(0.01)

    def _read(self, num=None):
        buff = bytearray()

        while self._ser.inWaiting():
            buff.extend(self._ser.read())

        if num is not None and len(buff) < num:
            time.sleep(0.5)
            while self._ser.inWaiting():
                buff.extend(self._ser.read())

        if len(buff) == 0:
            print("Tester not responding. Power cycle device.")
            self.Close()
            sys.exit(-2)

        return buff

    # ======================================================
    # Info
    # ======================================================
    def getTesterInfo(self):
        self._write("?")
        time.sleep(0.02)

        b = self._read().decode()
        tokens = b.split()

        if len(tokens) >= 3:
            return {
                'model': tokens[0] + " " + tokens[1],
                'version': tokens[2].replace(":", ""),
                'status': 'ok'
            }

        return {'status': 'unexpected tester reply'}

    def getSFPinfo(self):
        self._write("sfp")
        time.sleep(0.2)

        b = self._read(2250).decode()
        lines = b.split("\n")

        if "No SFP Inserted" in b:
            return {'status': 'no SFP detected'}

        try:
            for ln in lines:
                if "SFP Vendor" in ln:
                    vendor = ln.split()[2]
                if "Part Number" in ln:
                    part = ln.split()[2]
                if "SN" in ln:
                    serial_num = ln.split()[1]
                if "Wavelength" in ln:
                    wl = float(ln.split()[1])
                if "Temperature" in ln:
                    temp = float(ln.split()[1])
                if "Rx Power" in ln:
                    rx = float(ln.split()[2])
                if "Tx Power" in ln:
                    tx = float(ln.split()[2])
                    break
                if "Media" in ln:
                    dist = float(ln.split()[2])
                if "Bit Rate" in ln:
                    minr = float(ln.split()[2])
                    maxr = float(ln.split()[4])

            return {
                'vendor': vendor,
                'part-num': part,
                'serial': serial_num,
                'wavelength': wl,
                'distance-km': dist,
                'min-rate-gbps': minr,
                'max-rate-gbps': maxr,
                'temperature': temp,
                'rx-pow': rx,
                'tx-pow': tx,
                'status': 'ok'
            }

        except:
            return {'status': 'unexpected tester reply'}

    # ======================================================
    # Settings
    # ======================================================
    def setDataRate(self, rate_Gbps):
        kbps = int(float(rate_Gbps) * 1e6)
        self._write("setrate " + str(kbps))
        self.resetStats()

    def setPattern(self, patt):
        if patt in self._bertPatterns:
            self._write("setpat " + self._bertPatterns[patt])
            self.resetStats()
            return True
        return False

    def setSFPtxEnable(self, on):
        self._write("tx 1" if on else "tx 0")

    def resetStats(self):
        self._prevBitCount = -1
        self.timeStart = datetime.now()
        self._write("reset")

    # ======================================================
    # Helpers
    # ======================================================
    def _checkBERTpattern(self, byt):
        for p in self._bertPatterns:
            if self._bertPatterns[p] == chr(byt):
                return p
        return "unknown"

    # ======================================================
    # Stats
    # ======================================================
    def getStats(self):

        self._write("r")
        time.sleep(0.01)

        buff = bytearray()
        start = time.time()

        while len(buff) < 24:
            if self._ser.inWaiting():
                buff.extend(self._ser.read())
            else:
                time.sleep(0.01)

            if time.time() - start > 1:
                break

        if len(buff) < 24:
            return {'status': 'tester timeout'}

        b = buff

        try:
            currBitRateGbps = (
                float(
                    b[0]*2**24 +
                    b[1]*2**16 +
                    b[2]*2**8 +
                    b[3]
                ) / 1e9
            )

            patt = self._checkBERTpattern(b[4])

            rx = float(32768 - (b[5]*256 + b[6])) / 100
            tx = float(32768 - (b[7]*256 + b[8])) / 100
            temp = float(32768 - (b[12]*256 + b[13])) / 100

            bitCount = float(
                (b[15]*2**16 + b[16]*2**8 + b[17]) *
                2**(b[18]-24)
            )

            errCount = float(
                (b[19]*2**16 + b[20]*2**8 + b[21]) *
                2**(b[22]-24)
            )

            if bitCount <= self._prevBitCount or bitCount == 0:
                ber = -1
            else:
                ber = errCount / bitCount

            self._prevBitCount = bitCount

            elapsed = datetime.now() - self.timeStart
            elapsed = str(elapsed)[:-3]

            return {
                'datetime': datetime.utcnow().isoformat() + "Z",
                'duration': elapsed,
                'ber': ber,
                'bit-cnt': bitCount,
                'err-cnt': errCount,
                'rate-gbps': currBitRateGbps,
                'pattern': patt,
                'sfp-rx-pow': rx,
                'sfp-tx-pow': tx,
                'sfp-temp': temp,
                'eye-horz': None,
                'eye-vert': None,
                'status': 'ok'
            }

        except Exception as e:
            return {'status': str(e)}


# ==========================================================
# Printing
# ==========================================================
def __print(d, useJson=False):

    if useJson:
        print(json.dumps(d))
        return

    if 'model' in d:
        print(f"BERT Model: {d['model']} - Version {d['version']}")
        return

    if 'distance-km' in d:
        print(
            f"SFP: {d['serial']} ({d['vendor']}, {d['part-num']}) "
            f"{d['distance-km']}km {d['wavelength']}nm "
            f"{d['temperature']}C "
            f"Rx {d['rx-pow']}dBm "
            f"Tx {d['tx-pow']}dBm"
        )
        return

    if 'ber' in d:

        rate = d.get("rate-gbps", 0)

        line = (
            f"{d['duration']:>12}   "
            f"Rate: {rate:6.3f} Gbps   "
            f"BER: {d['ber']:13e}   "
            f"ErrCnt: {d['err-cnt']:10.0f}   "
            f"{d['status']}"
        )

        print(line, end="\r")
        return

    if 'status' in d:
        print(d['status'])


# ==========================================================
# Main
# ==========================================================
if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument("port", help="Serial port")
    parser.add_argument(
        "-r",
        "--rate",
        type=float,
        default=DEFAULT_RATE_GBPS,
        help="Rate in Gbps (default 4.250)"
    )
    parser.add_argument("-p", "--pattern")
    parser.add_argument("-f", "--frequency", type=float, default=1.0)
    parser.add_argument("-j", "--json", action="store_true")

    args = parser.parse_args()

    tester = EyeBERT_MicroX(
        args.port,
        datarate=args.rate,
        pattern=args.pattern
    )

    __print(tester.getTesterInfo(), args.json)
    __print(tester.getSFPinfo(), args.json)

    # CSV logging
    log_file = "ber_log.csv"
    time_between_samples = 30  # seconds (YOU CONTROL THIS)
    last_log = time.time()

    # Create CSV header if file doesn't exist
    try:
        with open(log_file, "x", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                "Datetime",
                "Elapsed",
                "RateGbps",
                "Pattern",
                "RxPower_dBm",
                "TxPower_dBm",
                "Temp_C",
                "BER",
                "BitCount",
                "ErrCount",
                "Status"
            ])
    except:
        pass

    # Main loop
    while True:

        start = time.time()

        # Keyboard commands
        if msvcrt.kbhit():
            cmd = input("\n>").strip()

            if cmd.lower() in ['q', 'quit']:
                tester.Close()
                sys.exit(0)

            elif cmd.lower() in ['r', 'reset']:
                tester.resetStats()

            elif cmd.lower() == 'sfp':
                __print(tester.getSFPinfo())

            elif cmd.lower().startswith("rate"):
                tok = cmd.split()

                if len(tok) == 2:
                    tester.setDataRate(float(tok[1]))

            elif cmd.lower().startswith("tx"):
                tok = cmd.split()

                if len(tok) == 2:
                    tester.setSFPtxEnable(tok[1].lower() == "on")

        # Read stats
        stats = tester.getStats()
        __print(stats, args.json)

        # CSV log
        if time.time() - last_log >= time_between_samples:

            last_log = time.time()

            with open(log_file, "a", newline="") as f:
                writer = csv.writer(f)

                writer.writerow([
                    stats.get("datetime"),
                    stats.get("duration"),
                    stats.get("rate-gbps"),
                    stats.get("pattern"),
                    stats.get("sfp-rx-pow"),
                    stats.get("sfp-tx-pow"),
                    stats.get("sfp-temp"),
                    stats.get("ber"),
                    stats.get("bit-cnt"),
                    stats.get("err-cnt"),
                    stats.get("status")
                ])

        # Polling delay
        elapsed = time.time() - start
        wait = (1 / args.frequency) - elapsed

        if wait > 0:
            time.sleep(wait)