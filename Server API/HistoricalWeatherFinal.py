import requests
import json
from datetime import datetime
class HistoricalWeatherFetcher:
    def __init__(self, base_url="https://archive-api.open-meteo.com/v1/archive"):
        self.base_url = base_url

    def fetch_weather(self, lat, lon, datetime_str, precipitation_threshold=1.0):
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

        params = {
            "latitude": lat,
            "longitude": lon,
            "start_date": date,
            "end_date": date,  # Single-day request
            "hourly": "temperature_2m,precipitation",
        }

        # Make the API request
        response = requests.get(self.base_url, params=params)
        if response.status_code == 200:
            data = response.json()
            try:
                response = requests.get(self.base_url, params=params)
                response.raise_for_status()  # Raise HTTPError for bad responses
                data = response.json()

                hourly_data = data['hourly']
                temperature = hourly_data['temperature_2m'][hour]
                precipitation = hourly_data['precipitation'][hour]
                exceeds_threshold = precipitation > precipitation_threshold

                return {
                    "latitude": lat,
                    "longitude": lon,
                    "date": date,
                    "temperature": temperature,
                    "precipitation": precipitation,
                    "rain": exceeds_threshold
                }
            except requests.exceptions.RequestException as e:
                return {"error": f"Failed to fetch data: {str(e)}"}
        else:
            return json.dumps({"error": f"Failed to fetch data. Status code: {response.status_code}"})


