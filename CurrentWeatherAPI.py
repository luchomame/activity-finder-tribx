import requests
from datetime import datetime
from geopy.geocoders import Nominatim

# API key for Weatherstack
weatherstack_api_key = "9a4c942813c7a26259bcc88f8113e0d1"

# Initialize geolocator for reverse geocoding
geolocator = Nominatim(user_agent="weather_app")
geolocation_cache = {}

# Mapping weather codes to descriptions
weather_code_mapping = {
    "Sunny": [113],
    "Cloudy": [116, 119, 122, 248],
    "Rain": [
        143, 176, 185, 200, 263, 266, 293, 296, 299, 302, 305, 308, 311, 314,
        317, 320, 323, 353, 359, 362, 365, 389
    ],
    "Snow": [
        179, 182, 227, 230, 260, 281, 284, 326, 329, 332, 338, 320, 368, 371,
        374, 377, 386, 392, 395
    ],
}

def get_city_from_coordinates(latitude, longitude):
    """
    Reverse geocodes latitude and longitude to find the city name.
    """
    coordinates = (latitude, longitude)
    if coordinates in geolocation_cache:
        return geolocation_cache[coordinates]

    try:
        location = geolocator.reverse(coordinates, language="en")
        city = location.raw.get("address", {}).get("city", "Unknown City")
        geolocation_cache[coordinates] = city
        return city
    except Exception:
        return "Unknown City"

def get_weather_condition(weather_code):
    """
    Maps a weather code to a descriptive condition.
    """
    for condition, codes in weather_code_mapping.items():
        if weather_code in codes:
            return condition
    return "Unknown"

def fetch_current_weatherstack_data(latitude, longitude):
    """
    Fetches current weather information using the Weatherstack API.
    Args:
        latitude (float): Latitude of the location.
        longitude (float): Longitude of the location.
    Returns:
        tuple: (weather_condition, temperature, precipitation, city_name)
    """
    city = get_city_from_coordinates(latitude, longitude)

    # Prepare the API request
    base_url = "http://api.weatherstack.com/current"
    params = {
        "access_key": weatherstack_api_key,
        "query": f"{latitude},{longitude}"
    }

    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status()  # Raise HTTPError for bad responses
        data = response.json()

        # Check for API-specific errors
        if not data.get("success", True):
            error_info = data.get("error", {}).get("info", "Unknown error")
            return f"API Error: {error_info}", None, None, city

        # Extract current weather data
        current_weather = data.get("current", {})
        weather_code = current_weather.get("weather_code")
        temperature = current_weather.get("temperature")
        precipitation = current_weather.get("precip", 0)

        weather_condition = get_weather_condition(weather_code) if weather_code else "Unknown"
        rain_or_snow = "Yes" if precipitation > 0 else "No"

        return f"Condition: {weather_condition}, Temperature: {temperature}°C, Rain/Snow: {rain_or_snow}", city

    except requests.RequestException as e:
        return f"API Request Failed: {e}", None, None, city
