import json
from dbscan import Dbscan


class MyService:
    def __init__(self):
        with open('seed_data.json', 'r') as file:
            self.seed_data = json.load(file)

    def get_data_from_coords(self, boundary, user_location, datetime_filter):
        """
        Filter data based on a boundary box and user location, with an optional date filter.
        """
        if not boundary or len(boundary) != 4 or not user_location or not datetime_filter:
            return {"error": "Invalid data provided"}, 400

        min_lat = min(point["lat"] for point in boundary)
        max_lat = max(point["lat"] for point in boundary)
        min_lon = min(point["lon"] for point in boundary)
        max_lon = max(point["lon"] for point in boundary)

        filtered_events = [
            event
            for event in self.seed_data
            if (min_lat <= event["coordinates"]["lat"] <= max_lat
            and min_lon <= event["coordinates"]["lon"] <= max_lon
            and event["start_time"] <= datetime_filter <= event["end_time"]) 
        ]

        response = {
            "user_location": user_location,
            "events": filtered_events,
            "datetime": datetime_filter
        }
        
        return response

    def run_dbscan(self, boundary, user_location, datetime_filter):
        """
        Filter data based on the boundary box, user location, and datetime, then run DBSCAN.
        """

        data = self.get_data_from_coords(boundary, user_location, datetime_filter)
        events = data["events"]
        

        # cluster_ids = Dbscan.main(events)
        
        # for event, cluster_id in zip(events, cluster_ids):
        #     event["cluster_id"] = cluster_id
        Dbscan.main(events)

        return {"user_location": user_location, "events": events, "datetime": datetime_filter}