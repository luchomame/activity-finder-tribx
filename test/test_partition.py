import sys
import os


sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../dataserver')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../dataserver/datastore')))

from utils.LoadConfig import LoadConfig 
from dataserver.datastore.ParititionData import PartitionData
from dataserver.datastore.LoadLocation import LoadLocation
from dataserver.datastore.Utils import load_json_as_dict
import pandas as pd 

def get_config() :
    config = LoadConfig()
    mapping_file=f"{config.get_config_var('DATA_MAPPING_FILE')}/mappings.json"
    mapping=load_json_as_dict(file_path=mapping_file)
    db_location=config.get_config_var('DB_FILES')
    print("Database location ", db_location)
    db_name=config.get_config_var('DB_NAME')
    return config,mapping,db_location,db_name
    
def setup_and_partition_data():
    config,test_config,db_location,db_name = get_config()
    obj = PartitionData(db_location=db_location,db_name=db_name)
    obj.set_mapping_configuration(configuration_json=test_config)
    df,dfTypes = obj.load_raw_data()
    rec = obj.get_partitions()
    obj.create_partition_lookup_table()
    overall_status,res = obj.create_partiton_tables(details=rec,drop=True)
    # for item in res.items():
    #     print(item)
    # rec = obj.get_top_k_records(table_nm="events_raw_data")
    # print(rec)
    obj.close_db()

def load_location_cache():
    config,test_config,db_location,db_name = get_config()
    obj = LoadLocation(db_location=db_location,db_name=db_name,partition_lookup_table="partitions_lookup")
    obj.create_location_cache_dim_table()
    obj.load_location_cache_data()
    # rec=obj.run_query(f"SELECT * from {obj.location_cache_table};")
    # print(rec)
    obj.close_db()


def get_records_from_location_cache():
    config,test_config,db_location,db_name = get_config()
    obj = LoadLocation(db_location=db_location,db_name=db_name,partition_lookup_table="partitions_lookup")
    rec=obj.run_query(f"SELECT * from {obj.location_cache_table};")
    print(len(rec))
    for r in rec[0:10]:
        print(r)
    obj.close_db()
    


        
if __name__ == "__main__":
    print("hello")
    
    config,test_config,db_location,db_name = get_config()
    obj = PartitionData(db_location=db_location,db_name=db_name)
    #print(obj.get_all_tables())
    query="select * from newyork_2025 LIMIT 20;"
    rec = obj.run_query(query=query)
    for r in rec:
        print(r)
    
    
    # config,test_config,db_location,db_name = get_config()
    # obj = PartitionData(db_location=db_location,db_name=db_name)
    # rec = obj.get_top_k_records(table_nm="newyork_2025",num_records=10)
    # for r in rec:
    #     print(r)
    #load_location_cache()
    #setup_and_partition_data()
    #load_location_cache()
    #get_records_from_location_cache()
    # config = LoadConfig()
    # db_location=config.get_config_var('DB_FILES')
    # db_name=config.get_config_var('DB_NAME')
    # print("Database location ", db_location)
    # obj = LoadLocation(db_location=db_location,db_name=db_name,partition_lookup_table="partitions_lookup")
    # q = obj.get_haversine_statement(inp_latitude=40.680134,inp_longitude=-73.994942)
    # sq = f"""
    # select * from newyork_2018 LIMIT 100;
    # """
    # sq = f"""select newyork_2018.event_name,newyork_2018.event_desc,newyork_2018.event_start_time,{obj.location_cache_table}.latitude,{obj.location_cache_table}.longitude,{obj.location_cache_table}.formatted_address, {q} AS distance from {obj.location_cache_table} 
    # INNER JOIN newyork_2018 ON {obj.location_cache_table}.lookup_address = newyork_2018.lookup_address 
    # order by distance ASC;
    # """
    #print(sq)
    # rec =obj.run_query(sq)
    # for item in rec[0:10]:
    #     print(item)
    
    #setup_and_partition_data()
    
    
    
    # config = LoadConfig()
    # print(config.get_config_var('DATASERVER_BASE'))
    # mapping_file=f"{config.get_config_var('DATA_MAPPING_FILE')}/mappings.json"
    # test_config=load_json_as_dict(file_path=mapping_file)
    # #print(test_config)
    
    # db_location=config.get_config_var('DB_FILES')
    # print(db_location)
    # obj = PartitionData(configuration_json=test_config,db_location=db_location)
    # #df,dfTypes = obj.load_raw_data()
    # rec = obj.get_partitions()
    # obj.create_partition_lookup_table()
    # obj.create_partiton_tables(details=rec,drop=True)
    # tbls = obj.get_tables()
    # # print(tbls)
    # #print(obj.get_table_columns(table_nm="newyork_2008"))
    # # #print(df)
    # # #print(dfTypes)
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    ###################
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