import duckdb
from dataserver.datastore.Decorators import record_time
from typing import List, Any, Union, Tuple
import pandas as pd 
import time 
from dataserver.datastore.Color import Color
from ..geocode.Geocode import GoogleGeocoder
from ..geocode.Geocode import Location

class LoadLocation:
    def __init__(self,db_location=None,db_name="events_data.db",partition_lookup_table="partitions_lookup",location_cache_table="location_cache") -> None:
        self._database_path=db_location
        self.location_cache_table=location_cache_table
        self.partition_lookup_table=partition_lookup_table
        self._database=db_name
        self._database_full=f"{self._database_path}/{self._database}"
        self.db_connection=duckdb.connect(database=self._database_full, read_only=False)
        self.geocode_client=GoogleGeocoder()
        # Candidate extensions: "spatial", "parquet", "sqlite_scanner", "substrait", "mysql"
        #self.db_connection.execute("INSTALL spatial;")  # Install if not already available
        #self.db_connection.execute("LOAD spatial;")     # Load to use in this session
        #print(self.db_connection.execute("SHOW EXTENSIONS;").fetchall())
     
    
    def get_haversine_statement(self,inp_latitude=None,inp_longitude=None,multiplier=1000):
        q=f"""
       2 * {6371*multiplier} * ASIN(SQRT(
        POWER(SIN((( (latitude) * PI()) / 180.0 - ({inp_latitude} * PI()) / 180.0) / 2), 2) + 
        COS((latitude * PI()) / 180.0) * COS(({inp_latitude} * PI()) / 180.0) * POWER(SIN(((longitude * PI()) / 180.0 - ({inp_longitude} * PI()) / 180.0) / 2), 2) ))
        """
        return q 
        
        
 
    def create_location_cache_dim_table(self): 
        try:
            self.db_connection.execute(f"""
        CREATE TABLE IF NOT EXISTS {self.location_cache_table} (
            lookup_address TEXT PRIMARY KEY,
            formatted_address TEXT,
            location_type TEXT,
            types TEXT,
            latitude DOUBLE,
            longitude DOUBLE
        );
    """)
            return True 
        except Exception as e:
          print(f"An error occurred in create_partition_lookup_table: {e}")
          return False 
        
    
    @record_time
    def run_query(self,query,as_df=False) -> Union[List[Any], pd.DataFrame]:
      if as_df is False:
        return self.db_connection.execute(query).fetchall()
      else:
        return self.db_connection.execute(query).fetchdf()
      
  
    @record_time
    def find_all_partitons(self):
        return self.run_query(query=f"SELECT * from {self.partition_lookup_table};")
    
    def find_locations_to_load(self,table_nm=None):
        query = f"""
        SELECT DISTINCT({table_nm}.lookup_address) as  lookup_address from {table_nm} LEFT JOIN {self.location_cache_table}
        ON {table_nm}.lookup_address =  {self.location_cache_table}.lookup_address
        WHERE {self.location_cache_table}.lookup_address is NULL;
        """
        
        
        return self.run_query(query=query)
        
    def find_distinct_addresses(self,table_nm=None):
        return self.run_query(query=f"SELECT DISTINCT(lookup_address) from {table_nm};")
    
    def insert_into_location_cache(self,location_obj:Location=None) -> bool:
        try:
            query=f"""
            INSERT INTO {self.location_cache_table} (lookup_address,
            formatted_address,
            location_type,
            types,
            latitude,
            longitude)
            VALUES
            (?,?,?,?,?,?);
            """
            #print(query)
           
            self.db_connection.execute(query, (
                location_obj.lookup_address,
                location_obj.formatted_address,
                location_obj.location_type,
                location_obj.types,
                location_obj.latitude,
                location_obj.longitude
            ))

            return True 
        except Exception as e:
            print(Color.red(f"Failed to insert into cache {e}"))
            return False 
            
            
        
    def load_location_cache_data(self):
        res = self.find_all_partitons()
        for table in res:
            table_nm=table[0]
            print(Color.blue(f"Loading addresses from partition started:{table_nm}"))
            counter=0
            total_requests=0
            total_locations=self.find_locations_to_load(table_nm=table_nm)
            print(f"Remaining locations for {table_nm}",len(total_locations))
            for addr in total_locations:
                if counter >= 500:
                    total_requests+=counter
                    print(Color.yellow(f"Due to rate limit snoozing for 1 min. Request processed : {total_requests}"))
                    time.sleep(60)
                    counter=0
                
                #print(type(addr),addr[0])
                loc_obj = self.geocode_client.get_location(address=addr[0])
                if loc_obj is not None:
                    self.insert_into_location_cache(location_obj=loc_obj)
                    #print("Remaining locations",len(total_locations)-1)
                    counter+=1
                
            print(Color.blue(f"Loading addresses from partition ended :{table[0]}. Processes : {total_requests}"))
            
            
            
  
            

    def close_db(self):
      self.db_connection.close()     
 
 