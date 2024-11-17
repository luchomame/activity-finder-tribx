# import requests
# import pandas as pd
# from datetime import datetime, timedelta

# def fetch_hourly_weather_data(lat, lon, start_year, end_year, hourly_params, timezone):
#     """
#     Fetch hourly weather data from Open-Meteo Archive API for a range of years.
#     Args:
#         lat (float): Latitude of the location.
#         lon (float): Longitude of the location.
#         start_year (int): Start year of the data.
#         end_year (int): End year of the data.
#         hourly_params (str): Comma-separated hourly data parameters (e.g., 'temperature_2m,precipitation').
#         timezone (str): Timezone for the data.
#     Returns:
#         pd.DataFrame: Consolidated DataFrame with hourly weather data.
#     """
#     base_url = "https://archive-api.open-meteo.com/v1/archive"
#     all_data = []

#     for year in range(start_year, end_year + 1):
#         start_date = f"{year}-01-01"
#         end_date = f"{year}-12-31"
#         params = {
#             "latitude": lat,
#             "longitude": lon,
#             "start_date": start_date,
#             "end_date": end_date,
#             "hourly": hourly_params,
#             "timezone": timezone
#         }

#         # Make the API request
#         response = requests.get(base_url, params=params)
#         if response.status_code == 200:
#             data = response.json()
#             hourly_data = pd.DataFrame(data['hourly'])
#             # Generate a date column based on the length of the data returned
#             hourly_data['date'] = pd.date_range(start=start_date, periods=len(hourly_data), freq='h')
#             all_data.append(hourly_data)
#             print(f"Data fetched for {year}")
#         else:
#             print(f"Failed to fetch data for {year}. Status code: {response.status_code}")

#     # Concatenate all data into a single DataFrame
#     return pd.concat(all_data, ignore_index=True)

# # Parameters for the API call
# latitude = 40.7143  # Latitude for New York City
# longitude = -74.006  # Longitude for New York City
# start_year = 2021
# end_year = 2023
# hourly_params = "temperature_2m,precipitation"  # Desired hourly data
# timezone = "America/New_York"

# # Fetch the data
# hourly_weather_data = fetch_hourly_weather_data(latitude, longitude, start_year, end_year, hourly_params, timezone)

# # Save the data to a CSV file
# output_file = "hourly_weather_2021_2023.csv"
# hourly_weather_data.to_csv(output_file, index=False)
# print(f"Data saved to {output_file}")
