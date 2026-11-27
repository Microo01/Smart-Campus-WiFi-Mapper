import csv


def get_wifi_health(signal):
    if signal >= 80:
        return "Excellent"
    elif signal >= 60:
        return "Good"
    elif signal >= 40:
        return "Fair"
    else:
        return "Poor"


def analyze_wifi():
    input_file = "data/wifi_data.csv"

    with open(input_file, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        print("\n========== WI-FI HEALTH ANALYZER ==========\n")

        for row in reader:
            signal = int(row["Signal"].replace("%", ""))
            health = get_wifi_health(signal)

            print(
                f"SSID: {row['SSID']} | "
                f"Signal: {signal}% | "
                f"Channel: {row['Channel']} | "
                f"Health: {health}"
            )


if __name__ == "__main__":
    analyze_wifi()