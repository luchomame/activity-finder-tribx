import duckdb
import json
from dbscan import Dbscan
from HistoricalWeatherFinal import HistoricalWeatherFetcher
import os
import csv


class MyService:
    current_dir = os.path.dirname(os.path.abspath(__file__))

    def __init__(self):
        self.weather_fetcher = HistoricalWeatherFetcher()

    def run_query(self, query, params=()):
        """
        Run a query with a temporary connection to avoid file locking issues.
        """
        duck_db_path = os.path.join(self.current_dir, "events_data.db")
        with duckdb.connect(duck_db_path) as conn:
            result = conn.execute(query, params).fetchall()
        return result

    def get_haversine_statement(
        self, inp_latitude=None, inp_longitude=None, multiplier=1
    ):
        """
        Generate SQL statement for Haversine distance calculation.
        """
        q = f"""
        2 * {3959 * multiplier} * ASIN(SQRT(
            POWER(SIN(((lc.latitude * PI()) / 180.0 - ({inp_latitude} * PI()) / 180.0) / 2), 2) + 
            COS((lc.latitude * PI()) / 180.0) * COS(({inp_latitude} * PI()) / 180.0) * 
            POWER(SIN(((lc.longitude * PI()) / 180.0 - ({inp_longitude} * PI()) / 180.0) / 2), 2)
        ))
        """
        return q

    def get_categories(self):
        query = f"""
        SELECT event_type from events_data.event_types_master
        """
        events = self.run_query(query)
        # array of tuples to array of strings
        categories = [{"category": event[0]} for event in events]

        return categories

    def get_data_from_coords(self, user_location, datetime_filter, max_distance_miles):
        """
        Filter data based on a boundary box and user location, with an optional date filter.
        """
        haversine_distance_sql = self.get_haversine_statement(
            inp_latitude=user_location["lat"], inp_longitude=user_location["lon"]
        )
        # 2024-11-05T10:00:00
        year = datetime_filter.split("-")[0]
        if int(year) < 2008:
            raise ValueError("Year must be 2008 or later.")

        # Define the query, using Haversine to filter by distance and datetime
        query = f"""
        WITH deduplicated AS (
            SELECT *,
                ROW_NUMBER() OVER (PARTITION BY event_name, event_start_time ORDER BY event_start_time) AS row_num
            FROM events_data.newyork_{year}
        )
        SELECT ny.event_name, ny.event_desc, ny.event_type, ny.event_start_time, ny.event_end_time,
    ROUND(lc.latitude, 4) AS lat, 
    ROUND(lc.longitude, 4) AS lon
        FROM deduplicated ny
        JOIN location_cache lc ON ny.lookup_address = lc.lookup_address
        WHERE ny.event_start_time <= CAST(? AS TIMESTAMP) 
        AND ny.event_end_time >= CAST(? AS TIMESTAMP)
        AND ({haversine_distance_sql}) <= {max_distance_miles}  -- Filter by miles
        AND row_num = 1 -- Deduplicate events
        """
        # Execute the query with datetime parameters
        events = self.run_query(query, (datetime_filter, datetime_filter))

        formatted_events = []
        for row in events:
            event = {
                "event_name": row[0],
                "event_desc": row[1],
                "event_type": row[2],
                "start_time": row[3],
                "end_time": row[4],
                "coordinates": {"lat": row[5], "lon": row[6]},
            }

            # Fetch weather data for event coordinates and start time

            formatted_events.append(event)
        weather_json = self.weather_fetcher.fetch_weather(
            lat=user_location["lat"],
            lon=user_location["lon"],
            datetime_str=datetime_filter,
        )
        print(weather_json)
        weather_data = weather_json
        response = {
            "user_location": user_location,
            "events": formatted_events,
            "weather": weather_data,
            "datetime": datetime_filter,
        }

        return response

    def run_dbscan(self, boundary, user_location, datetime_filter):
        """
        Filter data based on the boundary box, user location, and datetime, then run DBSCAN.
        """

        data = self.get_data_from_coords(boundary, user_location, datetime_filter)
        events = data["events"]

        Dbscan.main(events)

        return {
            "user_location": user_location,
            "events": events,
            "datetime": datetime_filter,
        }

    def close_connection(self):
        """
        Close the DuckDB connection.
        """
        if hasattr(self, "conn") and self.conn is not None:
            self.conn.close()
            self.conn = None
