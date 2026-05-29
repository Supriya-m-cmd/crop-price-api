import requests

BASE_URL = "http://127.0.0.1:8000"

# =========================================
# GET DISTRICTS
# =========================================

district_response = requests.get(
    f"{BASE_URL}/districts"
)

districts = district_response.json()["districts"]

print("\n===================================")
print("AVAILABLE DISTRICTS")
print("===================================")

for i, district in enumerate(districts):
    print(f"{i + 1}. {district}")

district_choice = int(
    input("\nSelect District Number: ")
)

selected_district = districts[district_choice - 1]

# =========================================
# GET MARKETS
# =========================================

market_response = requests.get(
    f"{BASE_URL}/markets/{selected_district}"
)

markets = market_response.json()["markets"]

if len(markets) == 0:

    print("\nNo markets available for this district.")
    exit()

print("\n===================================")
print("AVAILABLE MARKETS")
print("===================================")

for i, market in enumerate(markets):
    print(f"{i + 1}. {market}")

market_choice = int(
    input("\nSelect Market Number: ")
)

selected_market = markets[market_choice - 1]

# =========================================
# GET COMMODITIES
# =========================================

commodity_response = requests.get(
    f"{BASE_URL}/commodities/{selected_market}"
)

commodities = commodity_response.json()["commodities"]

if len(commodities) == 0:

    print("\nNo commodities available.")
    exit()

print("\n===================================")
print("AVAILABLE COMMODITIES")
print("===================================")

for i, commodity in enumerate(commodities):
    print(f"{i + 1}. {commodity}")

commodity_choice = int(
    input("\nSelect Commodity Number: ")
)

selected_commodity = commodities[commodity_choice - 1]

# =========================================
# PREDICT PRICE
# =========================================

predict_response = requests.get(

    f"{BASE_URL}/predict"
    f"?district={selected_district}"
    f"&market={selected_market}"
    f"&commodity={selected_commodity}"
)

result = predict_response.json()

# =========================================
# DISPLAY RESULT
# =========================================

print("\n===================================")
print("KISAN SATHI PRICE PREDICTION")
print("===================================")

if "error" in result:

    print("Error:", result["error"])

else:

    print(f"District           : {result['district']}")

    print(f"Market             : {result['market']}")

    print(f"Commodity          : {result['commodity']}")

    print(f"\nCurrent Price      : ₹{result['current_price']:.2f}")

    print(f"Predicted Price    : ₹{result['predicted_price']:.2f}")

    print(f"\nTemperature        : {result['temperature']} °C")

    print(f"Humidity           : {result['humidity']} %")

    print(f"Rainfall           : {result['rainfall']} mm")

    print(f"\nTrend              : {result['trend']}")

    print(f"Recommendation     : {result['recommendation']}")

print("\n===================================")