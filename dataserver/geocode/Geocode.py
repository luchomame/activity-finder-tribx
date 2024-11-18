from geopy.geocoders import Nominatim
import googlemaps
from datetime import datetime
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from googlemaps.exceptions import ApiError, Timeout, TransportError
from ..datastore.Color import Color
import time 

class Location(BaseModel):
    lookup_address: Optional[str] = None
    formatted_address: Optional[str] = None
    location_type: Optional[str] = None
    types: Optional[str] = None
    latitude: float = None 
    longitude: float = None
    
class Geocoder:
    def __init__(self, user_agent="TriBxLocFinder"):
        self.geolocator = Nominatim(user_agent=user_agent)
    
    def get_location(self, address):
        # Get the location for the given address
        location = self.geolocator.geocode(address)
 
        if location:
            latitude = location.latitude
            longitude = location.longitude
            return latitude, longitude
        else:
            
            return None, None
        
    def get_address(self,latitude,longitude):
        addr = str(latitude) + ',' + str(longitude)
        position = self.geolocator.reverse(addr)
        print(position)
        return position.address 
        




class GoogleGeocoder:
    
     def __init__(self, user_agent="TriBxLocFinder"):
        self.geolocator = googlemaps.Client(key='AIzaSyAoQj5K1L8J6CVsGwqnhBN-MSWGEeVOO2Y')
        self.max_retries=10
        self.delays=1
        self.multiplier=2
     
     
     
     
     def get_location(self, address):
        # Get the location for the given address        
        for attempt in range(self.max_retries):
            try:
                _location = self.geolocator.geocode(address)
                location=None
                if len(_location) > 0:
                    location=_location[0]
                    obj = Location(lookup_address=address,
                                formatted_address=location['formatted_address'],
                                location_type=location['geometry']['location_type'],
                                types=",".join(location['types']),
                                latitude=location['geometry']['location']['lat'],
                                longitude=location['geometry']['location']['lng']
                                )
                    
                    return obj
                
                
            except (ApiError, Timeout, TransportError) as e:
                delay = (self.multiplier ** attempt) * self.delays  # (2^attempt*1 sec)
                print(f"Geocode API failed due to {e}. Retrying after : {delay}. Attempt {attempt}")
                time.sleep(delay)
            
        return None      
    
     def get_address(self,latitude,longitude):
        #addr = str(latitude) + ',' + str(longitude)
        position = self.geolocator.reverse_geocode((latitude,longitude))
        #print(position)
        return position[0]
    
 
# geocoder = GoogleGeocoder()
# address = "water street between burling slip and broad street,  state street between whitehall street and battery place,  battery place between state street and 3 place,  south end avenue between albany street and west thames street,  west thames street between south end avenue and west street,  west street between west thames street and rector street,  state street between battery place and whitehall street,  water street between broad street and gouverneur lane,  gouverneur lane between water street and south street,  south street between gouverneur lane and fulton street,  pearl street between beekman street and frankfort street,  frankfort street between pearl street and gold street,  tillary street between brooklyn bridge boulevard and cadman plaza east,  cadman plaza west between tillary street and montague street,  montague street between cadman plaza west and hicks street,  columbia heights between pierrepont street and vine street,  old fulton street between everit street and prospect street,  prospect street between old fulton street and cadman plaza east,  frankfort street between gold street and pearl street,  water street between burling slip and gouverneur lane,  gouverneur lane between water street and south street,  south street between gouverneur lane and fulton street,  state street between whitehall street and battery place,  battery place between state street and 3 place,  liberty street between south end avenue and west street,  west street between liberty street and morris street,  state street between battery place and whitehall street,  water street between broad street and gouverneur lane,  gouverneur lane between water street and south street,  southstreet,  pearl street between beekman street and frankfort street,  frankfort street between pearl street and gold street,  tillary street between brooklyn bridge boulevard and cadman plaza east,  cadman plaza west between tillary street and montague street,  montague street between cadman plaza west and hicks street,  columbia heights between pierrepont street and vine street,  old fulton street between everit street and prospect street,  prospect street between old fulton street and cadman plaza east,  frankfort street between gold street and pearl street,  water street between burling slip and gouverneur lane,  gouverneur lane between water street and south street,  south street between gouverneur lane and fulton street,  state street between whitehall street and battery place,  battery place between state street and 3 place,  liberty street between south end avenue and west street,  west street between liberty street and morris street,  state street between battery place and whitehall street,  water street between broad street and gouverneur lane,  gouverneur lane between water street and south street,  southlary street and montague street,  montague street between cadman plaza west and hicks street,  columbia heights between pierrepont street and vine street,  old fulton street between everit street and prospect street,  prospect street between old fulton street and cadman plaza east,  frankfort street between gold street and pearl street,  water street between burling slip and gouverneur lane,  gouverneur lane between water street and south street,  south street between gouverneur lane and fulton street,  state street between whitehall street and battery place,  battery place between state street and 3 place,  liberty street between south end avenue and west street,  west street between liberty street and morris street,  state street between battery place and whitehall street,  water street between broad street and gouverneur lane,  gouverneur lane between water street and south street,  south street between old fulton street and cadman plaza east,  frankfort street between gold street and pearl street,  water street between burling slip and gouverneur lane,  gouverneur lane between water street and south street,  south street between gouverneur lane and fulton street,  state street between whitehall street and battery place,  battery place between state street and 3 place,  liberty street between south end avenue and west street,  west street between liberty street and morris street,  state street between battery place and whitehall street,  water street between broad street and gouverneur lane,  gouverneur lane between water street and south street,  south  battery place between state street and 3 place,  liberty street between south end avenue and west street,  west street between liberty street and morris street,  state street between battery place and whitehall street,  water street between broad street and gouverneur lane,  gouverneur lane between water street and south street,  south street between liberty street and morris street,  state street between battery place and whitehall street,  water street between broad street and gouverneur lane,  gouverneur lane between water street and south street,  south street between gouverneur lane and fulton street,  john street between water street and south street,  south street between fulton street and pine street,  burling slip between water street and south street manhattan, newyork, newyork"
# obj = geocoder.get_location(address)
# print(obj.latitude,obj.longitude, obj.formatted_address)
 