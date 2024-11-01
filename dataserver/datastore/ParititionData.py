

import duckdb
import pandas as pd 
from datastore.Decorators import record_time
 

class PartitionData:  
    def __init__(self,configuration_json) -> None:
        """
    configuration_json:
{
  "rawDataCSV": "/c/test/nycdata.csv",
  "city": "New York",
  "state": "New York",
  "csvMapping": [
    {"eventName": "csvColumnName event name", "pattern": null},
    {
      "eventDesc": "csvColumnName event details or default to Name",
      "pattern"  : null
    },
    {"eventType": "csvColumnName event name", "pattern": null},
    {"eventStartTime": "csvColumnName start time", "pattern": null},
    {"eventEndTime": "csvColumnName End time", "pattern": null},
    {
      "eventBorough": "If present we will combine it with address",
      "pattern"      : null
    },
    {"eventCity": "csvColumnName for city", "pattern": null},
    {"eventState": "csvColumnName for state", "pattern": null},
    {"eventZipCode": "csvColumnName zip code if present", "pattern": null},
    {
      "eventAddress": "Event address."                                     ,
      "pattern"     : "provide regex if colon separated or comma separated"
    }
  ]
}



        """
        ## If city is in csv we will use from there assuming we will get None here.   
        self._database="events_data.db"
        self.configuration_json=configuration_json
        self.city=configuration_json.get('city')
        self.state=configuration_json.get('state')
        self.csv=configuration_json.get('rawDataCSV')
        self.raw_table_name="events_raw_data"
        self.column_mapping= {
                     "eventName": "event_name",
                     "eventDesc": "event_desc",
                     "eventType" : "event_type",
                     "eventStartTime" : "event_start_time",
                     "eventEndTime" : "event_end_time",
                     "eventBorough" : "event_Borough",
                     "eventCity" : "event_city",
                     "eventState" : "event_state",
                     "eventZipCode" : "event_zipcode",
                     "eventAddress" : "event_address"
                     
                     }
        self.db_connection=duckdb.connect(database=self.database, read_only=False)
    
    
    def get_column_types(self,table_name):
      column_info_df = self.db_connection.execute(f"PRAGMA table_info('{table_name}')").fetchdf()
      column_types = dict(zip(column_info_df['name'], column_info_df['type']))
      return column_types
    
    def _build_select_as_clause(self):
      config=self.configuration_json['csvMapping']
      select_as_clause=[]
      time_dicts={}
      for mp in config:
        for key , source in mp.items():
          print(key,source)
          if key in self.column_mapping:
            if source is None:
              source="NULL" 
            else:
              source=f"\"{source}\""  
            
            if key == "eventStartTime":
              time_dicts[key]=source 
              
            if key == "eventEndTime":
              time_dicts[key]=source       
            
                
            if source=="NULL"  and key == "eventCity":
              source=f"'{self.city}'"
            if source=="NULL"  and key == "eventState":
              source=f"'{self.state}'"
            if key == "eventAddress":
              source=f"lower({source})"
              if mp.get('udf') is not None:
                time_dicts[key]=mp.get('udf')
              
              
                
                
            select_as_clause.append(f'{source} AS {self.column_mapping[key]}')
        
 
            
            
      #print(time_dicts)   
      select_as_clause.append(f"EXTRACT(YEAR FROM {time_dicts['eventStartTime']}) AS start_year")
      select_as_clause.append(f"EXTRACT(MONTH FROM {time_dicts['eventStartTime']}) AS start_month")
      select_as_clause.append(f"EXTRACT(EPOCH FROM {time_dicts['eventEndTime']} - {time_dicts['eventStartTime']}) / 60 AS duration_minutes")
      
      
      select_as_clause.append(f"{time_dicts['eventAddress']} as location")
      #select_as_clause.append(f"SPLIT_PART({time_dicts['eventAddress']},':',1) as location")
      
      return "SELECT " + ",\n       ".join(select_as_clause)
       

    @record_time
    def load_raw_data(self,store_raw_data=True):
      if store_raw_data:          
        try:
          print("Loading data...")
          select_as_clause = self._build_select_as_clause()
          print(f"CREATE OR REPLACE TABLE {self.raw_table_name} AS {select_as_clause} FROM read_csv_auto('{self.csv}')")
          self.db_connection.execute(f"CREATE OR REPLACE TABLE {self.raw_table_name} AS {select_as_clause} FROM read_csv_auto('{self.csv}')")
          df = self.db_connection.execute(f"SELECT * FROM {self.raw_table_name} LIMIT 10").fetchdf()
          types=self.get_column_types(table_name=self.raw_table_name)
          return df,types
        except Exception as e:
          print("Error in loading......",e)
        finally:
          print("Cleaning up resources")
        
      return None,None 
      
    @property
    def database(self):
      return self._database 

   
    def get_tables(self):
      query="SHOW TABLES;"
      rec = self.db_connection.execute(query).fetchall()
      tbls=[]
      for i in rec:
        tbls.append(i[0])
        
      return tbls
    
    @record_time
    def run_query(self,query):
      rec = self.db_connection.execute(query).fetchall()
      return rec 
    
 
      
          
    def close_db(self):
      self.db_connection.close() 
      

