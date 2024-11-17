import requests
from datetime import datetime

def fetch_weather(lat, lon, date, hour, timezone, precipitation_threshold=1.0):
    """
    Fetch weather data for a specific latitude, longitude, date, and hour.
    Args:
        lat (float): Latitude of the location.
        lon (float): Longitude of the location.
        date (str): Date in the format 'YYYY-MM-DD'.
        hour (int): Hour (0-23).
        timezone (str): Timezone for the data.
        precipitation_threshold (float): Threshold for precipitation (default: 1.0mm).
    Returns:
        dict: Weather data including inputs (lat, lon, date, hour), temperature, precipitation,
              and whether precipitation exceeds the threshold.
    """
    base_url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": date,
        "end_date": date,  # Single-day request
        "hourly": "temperature_2m,precipitation",
        "timezone": timezone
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
            return {
                "latitude": lat,
                "longitude": lon,
                "date": date,
                "hour": hour,
                "temperature": temperature,
                "precipitation": precipitation,
                "rain": exceeds_threshold
            }
        except IndexError:
            return {"error": "Invalid hour specified or no data available for this hour."}
    else:
        return {"error": f"Failed to fetch data. Status code: {response.status_code}"}



###################################################################################################
#Implementation

latitude = 51.5074  # Latitude for London
longitude = -0.1278  # Longitude for London
date = "2023-11-15"  # Example date
hour = 15  # Example hour (3 PM)
timezone = "Europe/London"


fetch_weather(latitude, longitude, date, hour, timezone)

