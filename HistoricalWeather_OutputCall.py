import pandas as pd

# Load the pre-saved weather data
data = pd.read_csv("hourly_weather_2021_2023.csv")

# Define latitude and longitude ranges for New York City
NYC_LAT_RANGE = (40.4774, 40.9176)
NYC_LON_RANGE = (-74.2591, -73.7004)

def validate_coordinates(latitude, longitude):
    """
    Validates whether the provided coordinates are within the NYC range.
    Args:
        latitude (float): Latitude to validate.
        longitude (float): Longitude to validate.
    Returns:
        bool: True if valid, False otherwise.
    """
    return NYC_LAT_RANGE[0] <= latitude <= NYC_LAT_RANGE[1] and NYC_LON_RANGE[0] <= longitude <= NYC_LON_RANGE[1]

def get_weather_for_coordinates(data, latitude, longitude, date, hour):
    """
    Get weather data (temperature, rain/snow) for specific coordinates, date, and hour.

    Args:
        data (pd.DataFrame): DataFrame containing weather data.
        latitude (float): Latitude of the location.
        longitude (float): Longitude of the location.
        date (str): Date in 'YYYY-MM-DD' format.
        hour (int): Hour in 24-hour format (0-23).

    Returns:
        str: Temperature and rain/snow status or an error message.
    """
    # Validate the coordinates
    if not validate_coordinates(latitude, longitude):
        return "Error: Coordinates are outside the New York City range."

    # Filter the data for the given date and hour
    timestamp = f"{date} {hour:02d}:00:00"
    filtered_data = data[data['date'] == timestamp]

    if not filtered_data.empty:
        temperature = filtered_data['temperature_2m'].iloc[0]
        precipitation = filtered_data['precipitation'].iloc[0]
        rain_or_snow = "Yes" if precipitation > 0 else "No"
        return f"Temperature: {temperature}°C, Rain/Snow: {rain_or_snow}"
    else:
        return "No data available for the specified date and time."

# Example User Input
latitude = float(input("Enter latitude (within NYC range): "))
longitude = float(input("Enter longitude (within NYC range): "))
date = input("Enter date (YYYY-MM-DD): ")
hour = int(input("Enter hour (0-23): "))

# Get and print weather data
result = get_weather_for_coordinates(data, latitude, longitude, date, hour)
print(result)
