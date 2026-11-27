import csv
import os
from collections import Counter
import matplotlib.pyplot as plt


INPUT_FILE = "data/wifi_data.csv"
OUTPUT_DIR = "output"


def load_data():
    with open(INPUT_FILE, "r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def generate_charts():
    rows = load_data()

    if not rows:
        print("No Wi-Fi data found.")
        return

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Signal Strength
    signals = []
    for row in rows:
        signal = row["Signal"].replace("%", "").strip()
        signals.append(int(signal))

    plt.figure(figsize=(8, 5))
    plt.bar(range(1, len(signals) + 1), signals)
    plt.xlabel("Network")
    plt.ylabel("Signal Strength (%)")
    plt.title("Wi-Fi Signal Strength")
    plt.ylim(0, 100)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/signal_strength.png")
    plt.close()

    # Channel Distribution
    channels = [row["Channel"] for row in rows]
    channel_counts = Counter(channels)

    plt.figure(figsize=(8, 5))
    plt.bar(
        list(channel_counts.keys()),
        list(channel_counts.values())
    )
    plt.xlabel("Wi-Fi Channel")
    plt.ylabel("Number of Networks")
    plt.title("Wi-Fi Channel Distribution")
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/channel_distribution.png")
    plt.close()

    # Health Status
    health = []

    for signal in signals:
        if signal >= 70:
            health.append("Excellent")
        elif signal >= 50:
            health.append("Good")
        elif signal >= 30:
            health.append("Fair")
        else:
            health.append("Poor")

    health_counts = Counter(health)

    plt.figure(figsize=(8, 5))
    plt.bar(
        list(health_counts.keys()),
        list(health_counts.values())
    )
    plt.xlabel("Health Status")
    plt.ylabel("Number of Networks")
    plt.title("Wi-Fi Health Status")
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/health_status.png")
    plt.close()

    print("===================================")
    print("   WI-FI VISUALIZATION COMPLETE")
    print("===================================")
    print("Created:")
    print("1. signal_strength.png")
    print("2. channel_distribution.png")
    print("3. health_status.png")


if __name__ == "__main__":
    generate_charts()