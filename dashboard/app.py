import streamlit as st
import pandas as pd

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="Smart Campus WiFi Health",
    page_icon="📶",
    layout="wide"
)

# --------------------------------------------------
# TITLE
# --------------------------------------------------

st.title("📶 Smart Campus WiFi Health & Congestion Mapper")
st.markdown("### Campus Network Monitoring Dashboard")
st.caption("Real-time analysis of detected Wi-Fi networks")

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

file_path = "data/wifi_data.csv"

try:
    df = pd.read_csv(file_path)

    # --------------------------------------------------
    # CLEAN DATA
    # --------------------------------------------------

    df["Signal"] = (
        df["Signal"]
        .astype(str)
        .str.replace("%", "", regex=False)
        .astype(int)
    )

    df["Channel"] = pd.to_numeric(
        df["Channel"], errors="coerce"
    )

    # NEW: Location column (agar CSV mein nahi hai to Unknown)
    if "Location" not in df.columns:
        df["Location"] = "Unknown"

    df["Location"] = (
        df["Location"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
    )

    # --------------------------------------------------
    # NEW: LOCATION FILTER (sidebar)
    # --------------------------------------------------

    all_locations = sorted(df["Location"].unique())

    st.sidebar.header("📍 Filter")

    selected_locations = st.sidebar.multiselect(
        "Location chuno",
        options=all_locations,
        default=all_locations
    )

    df = df[df["Location"].isin(selected_locations)]

    if df.empty:
        st.warning(
            "Koi location select nahi hai. "
            "Left sidebar se kam se kam ek location chuno."
        )
        st.stop()

    # --------------------------------------------------
    # HEALTH STATUS
    # --------------------------------------------------

    def health_status(signal):
        if signal >= 70:
            return "Excellent"
        elif signal >= 50:
            return "Good"
        elif signal >= 30:
            return "Fair"
        else:
            return "Poor"

    df["Health"] = df["Signal"].apply(health_status)

    # --------------------------------------------------
    # KPI CALCULATIONS
    # --------------------------------------------------

    total_networks = len(df)
    avg_signal = round(df["Signal"].mean(), 1)
    active_channels = df["Channel"].nunique()
    excellent = len(df[df["Health"] == "Excellent"])

    # --------------------------------------------------
    # KPI CARDS
    # --------------------------------------------------

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "📡 Networks Detected",
        total_networks
    )

    col2.metric(
        "📶 Average Signal",
        f"{avg_signal}%"
    )

    col3.metric(
        "📻 Active Channels",
        active_channels
    )

    col4.metric(
        "🟢 Excellent Networks",
        excellent
    )

    st.divider()

    # --------------------------------------------------
    # WIFI NETWORK DETAILS
    # --------------------------------------------------

    st.subheader("📋 WiFi Network Details")

    display_df = df[
        ["Location", "SSID", "BSSID", "Signal", "Channel",
         "Security", "Health"]
    ]

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # --------------------------------------------------
    # NEW: LOCATION-WISE ANALYSIS
    # --------------------------------------------------

    st.subheader("📍 Location-wise WiFi Analysis")

    location_df = (
        df.groupby("Location")
        .agg(
            Networks=("Signal", "count"),
            Avg_Signal=("Signal", "mean"),
            Best_Signal=("Signal", "max")
        )
        .round(1)
        .reset_index()
        .sort_values("Best_Signal", ascending=False)
    )

    loc_col1, loc_col2 = st.columns(2)

    with loc_col1:
        st.caption("Har location par kitne networks mile aur unka signal")
        st.dataframe(
            location_df,
            use_container_width=True,
            hide_index=True
        )

    with loc_col2:
        st.caption("Best Signal = us jagah ka sabse strong network")
        st.bar_chart(
            location_df.set_index("Location")[
                ["Best_Signal", "Avg_Signal"]
            ]
        )

    if len(location_df) > 1:
        best_loc = location_df.iloc[0]
        weak_loc = location_df.iloc[-1]

        st.success(
            f"✅ Sabse achha coverage: **{best_loc['Location']}** "
            f"(best signal {best_loc['Best_Signal']}%)"
        )
        st.error(
            f"⚠️ Sabse kamzor coverage: **{weak_loc['Location']}** "
            f"(best signal {weak_loc['Best_Signal']}%)"
        )

    st.divider()

    # --------------------------------------------------
    # CHARTS
    # --------------------------------------------------

    col1, col2 = st.columns(2)

    # Signal Strength
    with col1:

        st.subheader("📶 Signal Strength")

        signal_chart = df[
            ["SSID", "Signal"]
        ].copy()

        signal_chart = signal_chart.set_index("SSID")

        st.bar_chart(signal_chart)

    # Health Status
    with col2:

        st.subheader("❤️ WiFi Health Status")

        health_chart = (
            df["Health"]
            .value_counts()
        )

        st.bar_chart(health_chart)

    st.divider()

    # --------------------------------------------------
    # CHANNEL CONGESTION
    # --------------------------------------------------

    st.subheader("⚠️ Channel Congestion Analysis")

    channel_counts = (
        df["Channel"]
        .value_counts()
        .sort_index()
    )

    congestion_df = pd.DataFrame({
        "Channel": channel_counts.index.astype(str),
        "Networks": channel_counts.values
    })

    st.bar_chart(
        congestion_df.set_index("Channel")
    )

    # --------------------------------------------------
    # CONGESTION STATUS
    # --------------------------------------------------

    st.subheader("🚦 Congestion Status")

    for channel, count in channel_counts.items():

        if count <= 1:
            status = "🟢 Low"
        elif count <= 3:
            status = "🟡 Moderate"
        elif count <= 5:
            status = "🟠 High"
        else:
            status = "🔴 Very High"

        st.write(
            f"**Channel {int(channel)}** → "
            f"{count} network(s) → {status}"
        )

    st.divider()

    # --------------------------------------------------
    # NETWORK SUMMARY
    # --------------------------------------------------

    st.subheader("📊 Network Summary")

    summary_col1, summary_col2 = st.columns(2)

    with summary_col1:

        st.write(
            f"**Total WiFi networks:** "
            f"{total_networks}"
        )

        st.write(
            f"**Average signal strength:** "
            f"{avg_signal}%"
        )

        st.write(
            f"**Active channels:** "
            f"{active_channels}"
        )

    with summary_col2:

        st.write(
            f"**Excellent networks:** "
            f"{excellent}"
        )

        good = len(
            df[df["Health"] == "Good"]
        )

        fair = len(
            df[df["Health"] == "Fair"]
        )

        poor = len(
            df[df["Health"] == "Poor"]
        )

        st.write(
            f"**Good networks:** {good}"
        )

        st.write(
            f"**Fair / Poor networks:** "
            f"{fair + poor}"
        )

    st.divider()

    # --------------------------------------------------
    # RECOMMENDATION
    # --------------------------------------------------

    st.subheader("💡 Network Recommendation")

    if avg_signal >= 70:
        st.success(
            "Overall network signal quality is excellent."
        )

    elif avg_signal >= 50:
        st.warning(
            "Network quality is acceptable, "
            "but some areas may require improvement."
        )

    else:
        st.error(
            "Network signal quality is weak. "
            "Consider improving access point placement."
        )

    # --------------------------------------------------
    # DOWNLOAD DATA
    # --------------------------------------------------

    st.subheader("⬇️ Export Report")

    csv_data = df.to_csv(index=False)

    st.download_button(
        label="📥 Download WiFi Analysis CSV",
        data=csv_data,
        file_name="wifi_analysis_report.csv",
        mime="text/csv"
    )

except FileNotFoundError:

    st.error(
        "WiFi data file not found. "
        "Please check that "
        "'data/wifi_data.csv' exists."
    )

except Exception as e:

    st.error(
        f"An unexpected error occurred: {e}"
    )
