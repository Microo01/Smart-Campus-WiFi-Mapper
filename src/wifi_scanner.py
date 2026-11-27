import subprocess
import csv
import os
from datetime import datetime


def scan_wifi():
    command = [
        "netsh",
        "wlan",
        "show",
        "networks",
        "mode=bssid"
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore"
    )

    output = result.stdout
    networks = []

    current = {}

    for line in output.splitlines():
        line = line.strip()

        if line.startswith("SSID ") and ":" in line:
            if current:
                networks.append(current)
                current = {}

            current["SSID"] = line.split(":", 1)[1].strip()

        elif line.startswith("BSSID") and ":" in line:
            current["BSSID"] = line.split(":", 1)[1].strip()

        elif line.startswith("Signal") and ":" in line:
            current["Signal"] = line.split(":", 1)[1].strip()

        elif line.startswith("Channel") and ":" in line:
            current["Channel"] = line.split(":", 1)[1].strip()

        elif line.startswith("Authentication") and ":" in line:
            current["Security"] = line.split(":", 1)[1].strip()

        elif line.startswith("Encryption") and ":" in line:
            current["Encryption"] = line.split(":", 1)[1].strip()

    if current:
        networks.append(current)

    return networks


def save_to_csv(networks):
    file_path = "data/wifi_data.csv"

    os.makedirs("data", exist_ok=True)

    file_exists = os.path.exists(file_path)

    with open(file_path, "a", newline="", encoding="utf-8") as file:
        fieldnames = [
            "Timestamp",
            "SSID",
            "BSSID",
            "Signal",
            "Channel",
            "Security",
            "Encryption"
        ]

        writer = csv.DictWriter(file, fieldnames=fieldnames)

        if not file_exists or os.path.getsize(file_path) == 0:
            writer.writeheader()

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        for network in networks:
            row = {
                "Timestamp": timestamp,
                "SSID": network.get("SSID", ""),
                "BSSID": network.get("BSSID", ""),
                "Signal": network.get("Signal", ""),
                "Channel": network.get("Channel", ""),
                "Security": network.get("Security", ""),
                "Encryption": network.get("Encryption", "")
            }

            writer.writerow(row)


if __name__ == "__main__":
    networks = scan_wifi()

    print("\n========== Wi-Fi SCANNER ==========\n")

    for network in networks:
        print(network)

    save_to_csv(networks)

    print("\nData saved to data/wifi_data.csv")