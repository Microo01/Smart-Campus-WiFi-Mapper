import csv
from collections import Counter


def get_congestion_level(network_count, total_networks):
    if total_networks == 0:
        return "Unknown"

    percentage = (network_count / total_networks) * 100

    if percentage <= 20:
        return "Low"
    elif percentage <= 40:
        return "Moderate"
    elif percentage <= 60:
        return "High"
    else:
        return "Very High"


def analyze_congestion():
    input_file = "data/wifi_data.csv"

    with open(input_file, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    if not rows:
        print("No Wi-Fi data found.")
        return

    channels = [row["Channel"] for row in rows]
    channel_counts = Counter(channels)
    total_networks = len(rows)

    print("\n========== WI-FI CONGESTION ANALYZER ==========\n")

    for channel, count in sorted(channel_counts.items()):
        level = get_congestion_level(count, total_networks)

        print(
            f"Channel: {channel} | "
            f"Networks: {count} | "
            f"Congestion: {level}"
        )


if __name__ == "__main__":
    analyze_congestion()