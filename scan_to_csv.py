"""WiFi scan ko seedha data/wifi_data.csv mein save karta hai, jagah (Location) ke saath.

Use: project folder (jahan data/ folder hai) mein ye file rakho, phir:
    python scan_to_csv.py Library
ya sirf  python scan_to_csv.py  chalao, ye jagah ka naam puchega.
Columns: Timestamp,SSID,BSSID,Signal,Channel,Security,Encryption,Location
"""
import csv
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

CSV_PATH = Path(__file__).resolve().parent / "data" / "wifi_data.csv"
HEADER = ["Timestamp", "SSID", "BSSID", "Signal", "Channel", "Security", "Encryption", "Location"]


def parse(text):
    """netsh ke output se (ssid, bssid, signal, channel, security, encryption) nikalta hai."""
    rows = []
    ssid = security = encryption = bssid = signal = ""
    for line in text.splitlines():
        m = re.match(r"\s*SSID\s+\d+\s*:\s*(.*)", line)
        if m:
            ssid, security, encryption, bssid, signal = m.group(1).strip(), "", "", "", ""
            continue
        m = re.match(r"\s*Authentication\s*:\s*(.*)", line)
        if m:
            security = m.group(1).strip()
            continue
        m = re.match(r"\s*Encryption\s*:\s*(.*)", line)
        if m:
            encryption = m.group(1).strip()
            continue
        m = re.match(r"\s*BSSID\s+\d+\s*:\s*(.*)", line)
        if m:
            bssid = m.group(1).strip()
            continue
        m = re.match(r"\s*Signal\s*:\s*(.*)", line)
        if m:
            signal = m.group(1).strip()
            continue
        m = re.match(r"\s*Channel\s*:\s*(\d+)", line)
        if m and bssid:
            rows.append((ssid, bssid, signal, m.group(1), security, encryption))
    return rows


def ensure_location_column():
    """Purani CSV mein Location column nahi hai to jod deta hai (purani rows par 'Unknown')."""
    if not CSV_PATH.exists() or CSV_PATH.stat().st_size == 0:
        CSV_PATH.parent.mkdir(exist_ok=True)
        with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(HEADER)
        return
    with open(CSV_PATH, newline="", encoding="utf-8-sig") as f:
        data = [r for r in csv.reader(f) if r]
    if "Location" in data[0]:
        return
    data[0] = data[0] + ["Location"]
    data[1:] = [r + ["Unknown"] for r in data[1:]]
    with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(data)
    print("CSV mein Location column joda gaya (purani rows par 'Unknown').")


def main():
    location = " ".join(sys.argv[1:]).strip() or input("Ye kis jagah ka scan hai? (jaise Library): ").strip() or "Unknown"
    out = subprocess.run(
        ["netsh", "wlan", "show", "networks", "mode=bssid"],
        capture_output=True, text=True, errors="ignore",
    ).stdout
    rows = parse(out)
    if not rows:
        print("Koi network nahi mila. WiFi ON hai? 10 second ruk kar dobara try karo.")
        return
    ensure_location_column()
    if not CSV_PATH.read_bytes().endswith(b"\n"):
        with open(CSV_PATH, "a", newline="", encoding="utf-8") as f:
            f.write("\n")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(CSV_PATH, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        for r in rows:
            w.writerow([now, *r, location])
    print(f"{len(rows)} rows save hui ({location}): {CSV_PATH}")


if __name__ == "__main__":
    main()
