from fastapi import FastAPI
import pandas as pd
import joblib
import requests
import os
from dotenv import load_dotenv
from datetime import datetime
import warnings

warnings.filterwarnings("ignore")

# =========================================
# LOAD ENV VARIABLES
# =========================================

load_dotenv()

MANDI_API_KEY = os.getenv("MANDI_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

# =========================================
# CREATE FASTAPI APP
# =========================================

app = FastAPI()

# =========================================
# LOAD VEGETABLE MODEL
# =========================================

vegetable_model = joblib.load(
    "vegetable_price_model.pkl"
)

veg_state_encoder = joblib.load(
    "state_encoder.pkl"
)

veg_district_encoder = joblib.load(
    "district_encoder.pkl"
)

veg_market_encoder = joblib.load(
    "market_encoder.pkl"
)

veg_commodity_encoder = joblib.load(
    "commodity_encoder.pkl"
)

# =========================================
# LOAD CEREAL MODEL
# =========================================

cereal_model = joblib.load(
    "cereal_price_model.pkl"
)

cereal_state_encoder = joblib.load(
    "cereal_state_encoder.pkl"
)

cereal_district_encoder = joblib.load(
    "cereal_district_encoder.pkl"
)

cereal_market_encoder = joblib.load(
    "cereal_market_encoder.pkl"
)

cereal_commodity_encoder = joblib.load(
    "cereal_commodity_encoder.pkl"
)

# =========================================
# ALL COMMODITIES
# =========================================

all_commodities = sorted(list(set(

    list(veg_commodity_encoder.classes_) +

    list(cereal_commodity_encoder.classes_)

)))

# =========================================
# ALL MARKETS
# =========================================

all_markets = sorted(list(set(

    list(veg_market_encoder.classes_) +

    list(cereal_market_encoder.classes_)

)))

# =========================================
# VEGETABLE GROUP
# =========================================

vegetables = list(
    veg_commodity_encoder.classes_
)

# =========================================
# CEREAL GROUP
# =========================================

cereals = list(
    cereal_commodity_encoder.classes_
)

# =========================================
# DISTRICTS
# =========================================

districts = [

    "Bagalkot",
    "Ballari",
    "Belagavi",
    "Bengaluru Rural",
    "Bengaluru Urban",
    "Bidar",
    "Chamarajanagar",
    "Chikkaballapur",
    "Chikkamagaluru",
    "Chitradurga",
    "Dakshina Kannada",
    "Davanagere",
    "Dharwad",
    "Gadag",
    "Hassan",
    "Haveri",
    "Kalaburagi",
    "Kodagu",
    "Kolar",
    "Koppal",
    "Mandya",
    "Mysuru",
    "Raichur",
    "Ramanagara",
    "Shivamogga",
    "Tumakuru",
    "Udupi",
    "Uttara Kannada",
    "Vijayapura",
    "Yadgir"
]

# =========================================
# DISTRICT MARKET MAP
# =========================================

district_market_map = {

    "Dharwad": [
        "Hubli (Amaragol)",
        "Kundagol",
        "Kalagategi"
    ],

    "Belagavi": [
        "Belgaum",
        "Athani",
        "Gokak",
        "Bailahongal"
    ],

    "Mysuru": [
        "Mysore (Bandipalya)",
        "Nanjangud",
        "Hunsur"
    ],

    "Tumakuru": [
        "Tumkur",
        "Tiptur",
        "Kunigal",
        "Madhugiri"
    ],

    "Kolar": [
        "Kolar",
        "Mulabagilu",
        "Bangarpet",
        "Malur"
    ],

    "Hassan": [
        "Hassan",
        "Arasikere",
        "Sakaleshpura"
    ],

    "Mandya": [
        "Mandya",
        "Maddur",
        "Nagamangala",
        "Pandavapura"
    ],

    "Raichur": [
        "Raichur",
        "Sindhanur",
        "Lingasugur"
    ],

    "Ballari": [
        "Bellary",
        "Hospet",
        "Sirguppa"
    ]
}

# =========================================
# FALLBACK PRICES
# =========================================

fallback_prices = {

    "Tomato": 1800,
    "Onion": 2200,
    "Potato": 1500,
    "Carrot": 3000,
    "Brinjal": 2500,
    "Beans": 4000,
    "Rice": 3200,
    "Wheat": 2800,
    "Maize": 2100
}

# =========================================
# HOME ROUTE
# =========================================

@app.get("/")
def home():

    return {

        "message":
        "Kisan Sathi Hybrid Crop Price Prediction API Running"
    }

# =========================================
# GET DISTRICTS
# =========================================

@app.get("/districts")
def get_districts():

    return {

        "districts": districts
    }

# =========================================
# GET MARKETS
# =========================================

@app.get("/markets/{district}")
def get_markets(district: str):

    markets = district_market_map.get(
        district,
        all_markets
    )

    return {

        "district": district,

        "markets": markets
    }

# =========================================
# GET COMMODITIES
# =========================================

@app.get("/commodities/{market}")
def get_commodities(market: str):

    return {

        "market": market,

        "commodities": all_commodities
    }

# =========================================
# SAFE LABEL ENCODING
# =========================================

def safe_transform(encoder, value):

    if value in encoder.classes_:

        return encoder.transform(
            [value]
        )[0]

    return 0

# =========================================
# PREDICT ROUTE
# =========================================

@app.get("/predict")
def predict_price(

    district: str,
    market: str,
    commodity: str
):

    # =====================================
    # MODEL SELECTION
    # =====================================

    if commodity in vegetables:

        model = vegetable_model

        state_encoder = veg_state_encoder

        district_encoder = veg_district_encoder

        market_encoder = veg_market_encoder

        commodity_encoder = veg_commodity_encoder

        model_type = "Vegetable Model"

    elif commodity in cereals:

        model = cereal_model

        state_encoder = cereal_state_encoder

        district_encoder = cereal_district_encoder

        market_encoder = cereal_market_encoder

        commodity_encoder = cereal_commodity_encoder

        model_type = "Cereal Model"

    else:

        return {

            "error":
            "Commodity not supported"
        }

    # =====================================
    # FETCH MANDI DATA
    # =====================================

    mandi_url = (

        "https://api.data.gov.in/resource/"
        "9ef84268-d588-465a-a308-a864a43d0070"
    )

    mandi_params = {

        "api-key": MANDI_API_KEY,

        "format": "json",

        "limit": 10,

        "filters[state]": "Karnataka",

        "filters[commodity]": commodity
    }

    previous_price = fallback_prices.get(
        commodity,
        2000
    )

    arrival = 500

    try:

        mandi_response = requests.get(

            mandi_url,

            params=mandi_params,

            timeout=10
        )

        mandi_data = mandi_response.json()

        records = mandi_data.get(
            "records",
            []
        )

        if len(records) > 0:

            latest = records[0]

            print("API RECORD:", latest)

            # =========================
            # SAFE PRICE EXTRACTION
            # =========================

            price_value = latest.get(
                "modal_price"
            )

            if not price_value:

                price_value = latest.get(
                    "Modal Price"
                )

            if not price_value:

                price_value = fallback_prices.get(
                    commodity,
                    2000
                )

            previous_price = float(price_value)

            # =========================
            # SAFE ARRIVAL EXTRACTION
            # =========================

            arrival_value = latest.get(
                "arrival_quantity"
            )

            if not arrival_value:

                arrival_value = latest.get(
                    "Arrivals"
                )

            if not arrival_value:

                arrival_value = 500

            arrival = float(arrival_value)

        else:

            print("No mandi records found")

    except Exception as e:

        print(
            "Mandi API Error:",
            e
        )

    # =====================================
    # WEATHER API
    # =====================================

    temperature = 30

    humidity = 70

    rainfall = 0

    try:

        weather_url = (

            "https://api.openweathermap.org/data/2.5/weather"
        )

        weather_params = {

            "q": f"{district},IN",

            "appid": WEATHER_API_KEY,

            "units": "metric"
        }

        weather_response = requests.get(

            weather_url,

            params=weather_params,

            timeout=10
        )

        weather_data = weather_response.json()

        if "main" in weather_data:

            temperature = weather_data[
                "main"
            ]["temp"]

            humidity = weather_data[
                "main"
            ]["humidity"]

        if "rain" in weather_data:

            rainfall = weather_data[
                "rain"
            ].get(
                "1h",
                0
            )

    except Exception as e:

        print(
            "Weather API Error:",
            e
        )

    # =====================================
    # DATE FEATURES
    # =====================================

    current_date = datetime.now()

    # =====================================
    # SAFE ENCODING
    # =====================================

    state_code = safe_transform(

        state_encoder,

        "Karnataka"
    )

    district_code = safe_transform(

        district_encoder,

        district
    )

    market_code = safe_transform(

        market_encoder,

        market
    )

    commodity_code = safe_transform(

        commodity_encoder,

        commodity
    )

    # =====================================
    # CREATE INPUT DATA
    # =====================================

    data = pd.DataFrame([{

        "State": state_code,

        "District": district_code,

        "Market": market_code,

        "Commodity": commodity_code,

        "Arrival_Quintal": arrival,

        "Rainfall_mm": rainfall,

        "Temperature_C": temperature,

        "Humidity_%": humidity,

        "Previous_Price": previous_price,

        "year": current_date.year,

        "month": current_date.month,

        "day": current_date.day,

        "week": current_date.isocalendar()[1]
    }])

    # =====================================
    # PREDICTION
    # =====================================

    prediction = model.predict(data)

    predicted_price = float(
        prediction[0]
    )

    # =====================================
    # TREND ANALYSIS
    # =====================================

    if predicted_price > previous_price:

        trend = "Increasing"

        recommendation = "Hold Crop"

    else:

        trend = "Decreasing"

        recommendation = "Sell Now"

    # =====================================
    # RESPONSE
    # =====================================

    return {

        "model_used": model_type,

        "district": district,

        "market": market,

        "commodity": commodity,

        "current_price":
        round(previous_price, 2),

        "predicted_price":
        round(predicted_price, 2),

        "temperature":
        round(temperature, 2),

        "humidity":
        round(humidity, 2),

        "rainfall":
        round(rainfall, 2),

        "trend":
        trend,

        "recommendation":
        recommendation
    }