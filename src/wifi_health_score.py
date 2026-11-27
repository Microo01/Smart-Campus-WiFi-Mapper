import csv


def get_health_score(signal):
    if signal >= 80:
        return 100, "Excellent"
    elif signal >= 60:
        return 80, "Good"
    elif signal >= 40:
        return 60, "Fair"
    else:
        return 40, "Poor"


def calculate_health():
    input_file = "data/wifi_data.csv"

    with open(input_file, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        print("\n========== WI-FI HEALTH SCORE ==========\n")

        for row in reader:
            signal = int(row["Signal"].replace("%", ""))

            score, status = get_health_score(signal)

            print(
                f"SSID: {row['SSID']} | "
                f"Signal: {signal}% | "
                f"Health Score: {score}/100 | "
                f"Status: {status}"
            )


if __name__ == "__main__":
    calculate_health()