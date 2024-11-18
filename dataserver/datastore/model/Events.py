from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class Event(BaseModel):
    eventName: Optional[str] = None
    eventDesc: Optional[str] = None
    eventType: Optional[str] = None
    eventStartTime: Optional[datetime] = None  # Timestamp handling with `datetime`
    eventEndTime: Optional[datetime] = None    # Timestamp handling with `datetime`
    eventBorough: Optional[str] = None
    eventCity: Optional[str] = None
    eventState: Optional[str] = None
    eventZipCode: Optional[int] = None         # Zip code as integer
    eventAddress: Optional[str] = None
    lookupAddress: Optional[str] = None
    
    
