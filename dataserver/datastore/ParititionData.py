import duckdb
from typing import List, Any, Union, Tuple
 
import pandas as pd 
from dataserver.datastore.Decorators import record_time
from dataserver.datastore.LoadLocation import LoadLocation
import os 
from dataserver.datastore.Color import Color

class DBConnection():
  def __init__(self,db_location=None,db_name="events_data.db") -> None:
    self._database_path=db_location
    self._database=db_name
    self._database_full=f"{self._database_path}/{self._database}"
    print("Full database location",self._database_full)
    self._db_connection=duckdb.connect(database=self._database_full, read_only=False)
  
  @property
  def db_connection(self):
    return self._db_connection
  
  def close(self):
    if self._db_connection:
      self._db_connection.close()
      print("Database connection closed.")

class PartitionData:  
    def __init__(self,db_location=None,db_name="events_data.db") -> None:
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
        self._database_path=db_location
        self._database=db_name
        self._database_full=f"{self._database_path}/{self._database}"
        print("Full datbase location",self._database_full)   
        self.raw_table_name="events_raw_data"
        self.partition_lookup_table_name="partitions_lookup"
        self.location_cache_table="location_cache"
        self.db_connection=duckdb.connect(database=self._database_full, read_only=False)
        print(self.db_connection)
    
    
    def set_mapping_configuration(self,configuration_json=None):
      self.configuration_json=configuration_json
      self.city=configuration_json.get('city')
      self.state=configuration_json.get('state')
      self.csv=configuration_json.get('rawDataCSV')
      self.column_mapping= {
                     "eventName": "event_name",
                     "eventDesc": "event_desc",
                     "eventType" : "event_type",
                     "eventStartTime" : "event_start_time",
                     "eventEndTime" : "event_end_time",
                     "eventBorough" : "event_borough",
                     "eventCity" : "event_city",
                     "eventState" : "event_state",
                     "eventZipCode" : "event_zipcode",
                     "eventAddress" : "event_address"
                     
                     }
      
      
    
    def get_column_types(self,table_name) -> dict:
      column_info_df = self.db_connection.execute(f"PRAGMA table_info('{table_name}')").fetchdf()
      column_types = dict(zip(column_info_df['name'], column_info_df['type']))
      return column_types
    
    def _build_select_as_clause(self) -> str:
      config=self.configuration_json['csvMapping']
      select_as_clause=[]
      time_dicts={}
      for mp in config:
        for key , source in mp.items():
          #print(key,source)
          if key in self.column_mapping:
            if source is None:
              source="NULL" 
            else:
              source=f"\"{source}\""  
            
            if key == "eventStartTime":
              time_dicts[key]=source
              select_as_clause.append(f'CAST({source} AS VARCHAR) AS {self.column_mapping[key]}_str')
              source=f"CAST({source} AS TIMESTAMP)"
              
            if key == "eventEndTime":
              time_dicts[key]=source
              select_as_clause.append(f'CAST({source} AS VARCHAR) AS {self.column_mapping[key]}_str')
              source=f"CAST({source} AS TIMESTAMP)"    
              
                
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
    def load_raw_data(self,store_raw_data=True) -> Tuple[pd.DataFrame,int,dict]:
      print("current_working_dir = ",os.getcwd())
      if store_raw_data:          
        try:
          print("Loading data...")
          select_as_clause = self._build_select_as_clause()
          print(f"CREATE OR REPLACE TABLE {self.raw_table_name} AS {select_as_clause} FROM read_csv_auto('{self.csv}')")
          self.db_connection.execute(f"CREATE OR REPLACE TABLE {self.raw_table_name} AS {select_as_clause} FROM read_csv_auto('{self.csv}')")
          df = self.db_connection.execute(f"SELECT * FROM {self.raw_table_name} LIMIT 10").fetchdf()
          cnt = self.db_connection.execute(f"SELECT count(event_name) FROM {self.raw_table_name};").fetchone()
          types=self.get_column_types(table_name=self.raw_table_name)
          return df,cnt,types
        except Exception as e:
          print("Error in loading......",e)
        finally:
          print("Cleaning up resources")
        
      return None,None,None
      
    @property
    def database(self):
      return self._database 

   
    def get_all_tables(self):
      query="SHOW TABLES;"
      rec = self.db_connection.execute(query).fetchdf()
      tbls=[]
      for i in rec:
        tbls.append(i[0])
        
      return tbls
    
    @record_time
    def run_query(self,query,as_df=False) -> Union[List[Any], pd.DataFrame]:
      if as_df is False:
        return self.db_connection.execute(query).fetchall()
      else:
        return self.db_connection.execute(query).fetchdf()
      
    
    
    @record_time
    def get_partitions(self,as_df=False):
      return self.run_query(f"SELECT event_city as city , start_year as year , count(*) as records FROM {self.raw_table_name} group by event_city, start_year order by start_year;",as_df=as_df)
    

    def create_partition_lookup_table(self):       
        try:
            self.db_connection.execute(f"""
        CREATE TABLE IF NOT EXISTS {self.partition_lookup_table_name} (
            table_nm TEXT PRIMARY KEY,
            city TEXT,
            year INT
        );
    """)
            return True 
        
        except Exception as e:
          print(f"An error occurred in create_partition_lookup_table: {e}")
          return False
    
            
    def insert_into_partition_lookup_table(self, table_nm, city, year):
      city=city.lower()
      table_nm=table_nm.lower()
      try:
        self.db_connection.execute(
            f"""
            INSERT INTO {self.partition_lookup_table_name} (table_nm, city, year)
            VALUES (?, ?, ?)
            """,
            (table_nm, city, year)
        )
        return True
      except Exception as e:
        print(f"An error occurred in insert_into_partition_lookup_table: {e}")
        return False   

    
    def is_partition_table_exists(self, city=None, year=None) -> bool:
        res= self.get_partition_table(city=city,year=year) 
        #print(f"Partition table found in look up",res)
        if res is not None:
          return True
        return False
         
    def get_partition_table(self, city=None, year=None) -> str:
      city=city.lower()
      try:
        cursor = self.db_connection.execute(
            f"""
            SELECT table_nm FROM {self.partition_lookup_table_name} 
            WHERE city = ? AND year = ? 
            LIMIT 1;
            """,
            (city, year)
        )
        result = cursor.fetchone()
       # print("partitions look up res::",result)
        if result is not None and len(result) == 1:
          return result[0]
        else:
          None
      except Exception as e:
        print(f"An error occurred in get_partition_table: {e}")
        return None

    def get_partition_lookup_table_data(self):
      query=f"select * from {self.partition_lookup_table_name};"
      return self.run_query(query=query)
    
    def drop_table(self,table_nm=None):
      query=f"DROP TABLE IF EXISTS {table_nm};"
      try:
        #print(f"Dropping Table!! {table_nm}")
        self.db_connection.execute(query)
        return True
      except Exception as e:
        print(f"An error occurred in drop_table {table_nm}: {e}")
        return False 
        
    
    # def prep_new_columns(self):
    #   q="lower(event_address || ' ' || coalesce(event_borough, '') || ', ' || event_city || ', ' || event_state) AS lookup_address"location_type TEXT
    #   q.append("")
    
    @record_time
    def create_partiton_tables(self,details=[],drop=False):
      results={}
      total_count=0
      for city,year,count in details:
        if year is None or city is None:
          continue
        table_nm=f"{city}_{year}".lower() 
        if drop is True:
          self.drop_table(table_nm=table_nm)
        
        lookup_address="TRIM(lower(event_address || ' ' || coalesce(event_borough, '') || ', ' || event_city || ', ' || event_state)) AS lookup_address"
        try:
          self.db_connection.execute(f"CREATE TABLE IF NOT EXISTS {table_nm} AS SELECT *  , {lookup_address} FROM {self.raw_table_name} WHERE event_city=? AND start_year=?;", (city, year))
          if self.is_partition_table_exists(city=city,year=year) is False:
            self.insert_into_partition_lookup_table(table_nm=table_nm,city=city,year=year)
          results[table_nm] = { "partion_columns" : f"{city},{year}" , "records" : count, "status" : "SUCCESS"}
          total_count=total_count+count
          print(Color.green(f"Successfully Created partition for {Color.blue(f'{city} {year}')}"), Color.green(f"Partition name : {Color.blue(f'{table_nm}')}."), Color.green(f"Records inserted :"), Color.blue(count))
          
        except Exception as e:
          results[table_nm] = { "partion_columns" : f"{city},{year}" , "records" : count, "status" : "FAILED"}
          print(f"Failed Created partition for {city} {year} : Partition name : {table_nm}. Records inserted : {count}")
          print(f"An error occurred: {e}")
          return False,results
      
      print(Color.yellow(f"Total rows distributed are {total_count}"))
      return True,results 
      
      
    def get_table_columns(self,table_nm=None):
      return self.db_connection.execute(f"""SELECT column_name, data_type
FROM information_schema.columns
WHERE table_name = '{table_nm}';""").fetchall()
    
    
    
    def get_events_in_radius(self,partition_table=None,inp_latitude=None,inp_longitude=None,radius=None,location_obj=None,as_df=False):
        location_obj = LoadLocation(db_location=self._database_path,db_name=self._database)
        haversine_func = location_obj.get_haversine_statement(inp_latitude=inp_latitude,inp_longitude=inp_longitude)
        print(haversine_func)
        location_cache_table=location_obj.location_cache_table
        qq = f"""
        select {location_cache_table}.lookup_address,{partition_table}.event_name,{partition_table}.event_desc,{partition_table}.event_start_time_str,{location_cache_table}.latitude,{location_cache_table}.longitude,{location_cache_table}.formatted_address,{location_cache_table}.types, {haversine_func} AS distance 
        from {location_cache_table} 
        INNER JOIN {partition_table} ON {location_cache_table}.lookup_address = {partition_table}.lookup_address 
        where distance <= {radius} 
        order by distance ASC;
        """
        print("Query :: ",qq)
        return self.run_query(query=qq,as_df=as_df)

      
      
        
      
    def get_top_k_records(self,table_nm=None,num_records=10):
      return self.run_query(f"SELECT * FROM {table_nm} LIMIT {num_records};")
      
               
    def close_db(self):
      self.db_connection.close() 
      

   