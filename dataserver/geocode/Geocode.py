from geopy.geocoders import Nominatim

class Geocoder:
    def __init__(self, user_agent="TriBxLocFinder"):
        self.geolocator = Nominatim(user_agent=user_agent)
    
    def get_coordinates(self, address):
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
        
      
 
geocoder = Geocoder()
address = "New York, Manhattan, fort tryon park)"
latitude, longitude = geocoder.get_coordinates(address)

if latitude is not None and longitude is not None:
    print(f"Latitude: {latitude}, Longitude: {longitude}")
else:
    print("Address not found.")

# print("Getting addres from longitude abad latitude")
# print(geocoder.get_address(latitude=latitude,longitude=longitude))