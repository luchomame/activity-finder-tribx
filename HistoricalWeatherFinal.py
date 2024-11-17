import requests
import json
from datetime import datetime

def fetch_weather_for_datetime_as_json(lat, lon, datetime_str, precipitation_threshold=1.0):
    """
    Fetch weather data for a specific latitude, longitude, and datetime, and return it as JSON.
    Args:
        lat (float): Latitude of the location.
        lon (float): Longitude of the location.
        datetime_str (str): Datetime in the format 'YYYY-MM-DDTHH:MM:SS'.
        precipitation_threshold (float): Threshold for precipitation (default: 1.0mm).
    Returns:
        str: JSON string with weather data including inputs (lat, lon, date, hour), temperature, precipitation,
             and whether precipitation exceeds the threshold.
    """
    try:
        # Parse the datetime string into date and hour
        dt = datetime.fromisoformat(datetime_str)
        date = dt.strftime("%Y-%m-%d")
        hour = dt.hour
    except ValueError:
        return json.dumps({"error": "Invalid datetime format. Expected 'YYYY-MM-DDTHH:MM:SS'."})

    base_url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": date,
        "end_date": date,  # Single-day request
        "hourly": "temperature_2m,precipitation",
    }

    # Make the API request
    response = requests.get(base_url, params=params)
    if response.status_code == 200:
        data = response.json()
        try:
            hourly_data = data['hourly']
            # Extract data for the specific hour
            temperature = hourly_data['temperature_2m'][hour]
            precipitation = hourly_data['precipitation'][hour]
            exceeds_threshold = precipitation > precipitation_threshold

            # Build the result as a dictionary
            result = {
                "latitude": lat,
                "longitude": lon,
                "date": date,
                "hour": hour,
                "temperature": temperature,
                "precipitation": precipitation,
                "rain": exceeds_threshold
            }

            # Return as a JSON string
            return json.dumps(result)
        except IndexError:
            return json.dumps({"error": "Invalid hour specified or no data available for this hour."})
    else:
        return json.dumps({"error": f"Failed to fetch data. Status code: {response.status_code}"})

### Example Implementation ### 
latitude = 40.712  # Latitude for Los Angeles
longitude = -74.000 # Longitude for Los Angeles
datetime_str = "2024-06-06T08:00:00"  # Example datetime
precipitation_threshold = 1.0  # Example threshold

# Fetch the data for the specific datetime
weather_data_json = fetch_weather_for_datetime_as_json(latitude, longitude, datetime_str, precipitation_threshold)

print(weather_data_json)
