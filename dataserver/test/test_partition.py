import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from datastore.ParititionData import PartitionData
from datastore.Utils import load_json_as_dict
import pandas as pd 
if __name__ == "__main__":
    print("hello")
    test_config=load_json_as_dict(file_path="config/mappings.json")
    print(test_config)
#     test_config={
#   "rawDataCSV": "data/NYC_Permitted_Event_Information_-_Historical_20241028.csv",
#   "city": "New York",
#   "state": "New York",
#   "csvMapping": [
#     {"eventName": "Event Name", "pattern": None},
#     {"eventDesc": "Event Name", "pattern": None},
#     {"eventType": "Event Type", "pattern": None},
#     {"eventStartTime": "Start Date/Time", "pattern": None},
#     {"eventEndTime": "End Date/Time", "pattern": None},
#     {"eventBorough": "Event Borough", "pattern": None},
#     {"eventCity": None, "pattern": None},
#     {"eventState": None, "pattern": None},
#     {"eventZipCode": None, "pattern": None},
#     {"eventAddress": "Event Location" ,"pattern": "provide regex if colon separated"}
#   ]
# }

    obj = PartitionData(configuration_json=test_config)
    df,dfTypes = obj.load_raw_data()
    #tbls = obj.get_tables()
    #print(tbls)
    #rec = obj.run_query("SELECT event_city , event_borough, event_state , location FROM events_raw_data GROUP BY event_city , event_borough , event_state , location;")
    rec = obj.run_query("SELECT distinct(start_year) as year FROM events_raw_data;")
    print(rec)
    
    #print(df)
    #print(dfTypes)
    obj.close_db()
    
    