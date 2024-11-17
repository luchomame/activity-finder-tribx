import requests
import json

def fetch_weather_for_hour_as_json(lat, lon, date, hour, timezone, precipitation_threshold=1.0):
    """
    Fetch weather data for a specific latitude, longitude, date, and hour, and return it as JSON.
    Args:
        lat (float): Latitude of the location.
        lon (float): Longitude of the location.
        date (str): Date in the format 'YYYY-MM-DD'.
        hour (int): Hour (0-23).
        timezone (str): Timezone for the data.
        precipitation_threshold (float): Threshold for precipitation (default: 1.0mm).
    Returns:
        str: JSON string with weather data including inputs (lat, lon, date, hour), temperature, precipitation,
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

            # Build the result as a dictionary
            result = {
                "latitude": lat,
                "longitude": lon,
                "date": date,
                "hour": hour,
                "temperature": temperature,
                "precipitation": precipitation,
                "exceeds_threshold": exceeds_threshold
            }

            # Return as a JSON string
            return json.dumps(result)
        except IndexError:
            return json.dumps({"error": "Invalid hour specified or no data available for this hour."})
    else:
        return json.dumps({"error": f"Failed to fetch data. Status code: {response.status_code}"})
