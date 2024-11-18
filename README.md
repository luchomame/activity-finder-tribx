# Interactive Activity Finder

#### Architecture Diagram
![alt text](image.png)

#### Data Server Tier
###### Sample Data Size
25+ million New york city public events records from 2009-2024. 
\href{https://data.cityofnewyork.us/City-Government/NYC-Permitted-Event-Information-Historical/bkfu-528j/explore/query/SELECT%0A%20%20%60event_id%60%2C%0A%20%20%60event_name%60%2C%0A%20%20%60start_date_time%60%2C%0A%20%20%60end_date_time%60%2C%0A%20%20%60event_agency%60%2C%0A%20%20%60event_type%60%2C%0A%20%20%60event_borough%60%2C%0A%20%20%60event_location%60%2C%0A%20%20%60event_street_side%60%2C%0A%20%20%60street_closure_type%60%2C%0A%20%20%60community_board%60%2C%0A%20%20%60police_precinct%60/page/aggregate}{NYC Permitted Event Data}

  

###### Data Ingestion
The data ingestion process begins by loading raw CSV files, which may be mounted or stored in a bucket. This design leverages few ***innovations*** to optimize data ingestion and preparation:


1. ***Dynamic CSV Ingestion with Custom Header Mapping and UDF Support:*** This feature allows ingestion of different CSV files with varied headers. Users can provide a configurable mapping of headers, enabling ingestion of dynamic data without relying on a fixed CSV format. User can also provide user defined function (UDF).
```
{
    "rawDataCSV": "data/NYC_Permitted_Event_Information_-_Historical_20241028.csv",
    "city": "New York",
    "state": "New York",
    "csvMapping": [
      {"eventName": "Event Name", "udf": null},
      {"eventDesc": "Event Name", "udf": null},
      {"eventType": "Event Type", "udf": null},
      {"eventStartTime": "Start Date/Time", "udf": null},
      {"eventEndTime": "End Date/Time", "udf": null},
      {"eventBorough": "Event Borough", "udf": null},
      {"eventCity": null, "udf": null},
      {"eventState": null, "udf": null},
      {"eventZipCode": null, "udf": null},
      {"eventAddress": "Event Location" ,"udf": "SPLIT_PART(\"Event Location\",':',1)"}
    ]
  }

Code generation based on above : 
CREATE OR REPLACE TABLE events_raw_data AS SELECT "Event Name" AS event_name,
       "Event Name" AS event_desc,
       "Event Type" AS event_type,
       "Start Date/Time" AS event_start_time,
       "End Date/Time" AS event_end_time,
       "Event Borough" AS event_Borough,
       'New York' AS event_city,
       'New York' AS event_state,
       NULL AS event_zipcode,
       lower("Event Location") AS event_address,
       EXTRACT(YEAR FROM "Start Date/Time") AS start_year,
       EXTRACT(MONTH FROM "Start Date/Time") AS start_month,
       EXTRACT(EPOCH FROM "End Date/Time" - "Start Date/Time") / 60 AS duration_minutes,
       SPLIT_PART("Event Location",':',1) as location FROM read_csv_auto('data/NYC_Permitted_Event_Information_-_Historical_20241028.csv')

```

2. ***Dynamic Data Partitions:*** Partitions are created based on city and year combinations from the raw data, allowing for quicker API responses. Data server based on user request would detect partition and return records. 

3. ***Deriving Latitude/Longitude from Event Address:*** : Unique addresses are batch-processed to obtain latitude and longitude, which are cached to avoid duplicate requests. This lat/long data enables efficient retrieval of events within a specified radius using the Haversine formula. We will also need to develop an in DB function for Haversine distance. Using Python library would make it out of process and wont be performant. 

###### NLP Pipeline
***Events Tagging***: The process of event tagging involves classifying events into various tags : Family , Outdoors & Nature , Movies & Theater, Festival , Games & Recreation , History & Culture, Science ,Cooking & Baking. As part of finding relevant labels/tags for each event we are relying on event_name or event_description. We plan to train a Deep Neural network for this classification.

Steps would involve : 
1. From raw text remove stop words, punctuation , apply lowercase.
2. Tokenize the event description. Create a vector(fixed length) for each token using Word2Vec. 
3. To get vector for entire description. Use MaxPool from all vectors. Pick max value from columns of matrix created from token vectors. 
4. Additional ***innovative*** idea to add here is detect keywords using an NER model like Spacy and vectorize those well. Take weighted sum of both vectors (raw and keyword) to create final vector.
5. Use these vectors for training and evaluation using BERT (Bidirectional Encoder Representations from Transformers) for multi-label classification.  
6. Evaluation metrics would include F1 score, precision and recall.
7. This model would be applied to all partitioned data to attache event tags. 


#### API Server Tier
1. ***DBSCAN*** : We will implement an API to retrieve points of interest by querying a database with specified parameters: event type, geographic coordinates, and a distance radius. After obtaining the relevant locations, we will apply DBSCAN clustering to create a more intuitive and interactive user experience on the map.


#### UI Tier



 