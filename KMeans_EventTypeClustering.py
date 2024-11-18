import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import OneHotEncoder
from datetime import datetime
import json

# --------------------
# Step 1: Data Preparation
# --------------------

# Example event dataset -- REPLACE with actual json event output 
event_data = pd.DataFrame([
    {'event_name': 'Stone Street Pedestrian Mall', 'event_desc': 'Street Market', 'event_type': 'Street Event', 
     'start_time': datetime(2023, 5, 15, 11, 0), 'end_time': datetime(2023, 11, 5, 22, 0), 
     'latitude': 40.7063239, 'longitude': -74.01122079999999},
    {'event_name': 'Central Park Summer Stage', 'event_desc': 'Outdoor Concert', 'event_type': 'Music Event', 
     'start_time': datetime(2023, 6, 1, 18, 0), 'end_time': datetime(2023, 8, 31, 23, 0), 
     'latitude': 40.785091, 'longitude': -73.968285},
    {'event_name': 'Broadway Show', 'event_desc': 'Theater Performance', 'event_type': 'Theater Event', 
     'start_time': datetime(2023, 3, 1, 19, 0), 'end_time': datetime(2023, 12, 31, 22, 30), 
     'latitude': 40.759011, 'longitude': -73.984472},
    {'event_name': 'NYC Marathon', 'event_desc': 'City Marathon', 'event_type': 'Sports Event', 
     'start_time': datetime(2023, 11, 5, 8, 0), 'end_time': datetime(2023, 11, 5, 17, 0), 
     'latitude': 40.712776, 'longitude': -74.005974},
    {'event_name': 'Tech Conference 2023', 'event_desc': 'Annual Tech Conference', 'event_type': 'Conference', 
     'start_time': datetime(2023, 9, 10, 9, 0), 'end_time': datetime(2023, 9, 12, 17, 0), 
     'latitude': 40.748817, 'longitude': -73.985428},
])


# --------------------
# Step 2: Clustering Implementation
# --------------------

# Encode event types
encoder = OneHotEncoder()
encoded_event_types = encoder.fit_transform(event_data[['event_type']]).toarray()

# Apply K-Means clustering
num_clusters = 3  # Define the number of clusters
kmeans = KMeans(n_clusters=num_clusters, random_state=42)
event_data['event_type_cluster'] = kmeans.fit_predict(encoded_event_types)

# --------------------
# Step 3: Recommendation Function
# --------------------

def recommend_similar_events(event_input, event_data):
    """
    Recommend similar events based on event type clustering, returning results in JSON format 
    with 'cluster_id' added.

    Args:
        event_input (dict): The input event dictionary with event details.
        event_data (pd.DataFrame): DataFrame containing event details and cluster labels.

    Returns:
        str: JSON-formatted string of recommended events with 'cluster_id'.
    """
    # Find the target event's cluster
    target_event = event_data[event_data['event_name'] == event_input['event_name']]
    if target_event.empty:
        return json.dumps([])  # Return an empty JSON array if the event is not found

    target_cluster = target_event['event_type_cluster'].iloc[0]
    
    # Find other events in the same cluster
    recommendations = event_data[
        (event_data['event_type_cluster'] == target_cluster) & 
        (event_data['event_name'] != event_input['event_name'])  # Exclude the input event
    ]
    
    # Convert recommendations to a list of dictionaries
    recommendations_list = []
    for _, row in recommendations.iterrows():
        recommendation = {
            'event_name': row['event_name'],
            'event_desc': row['event_desc'],
            'event_type': row['event_type'],
            'start_time': row['start_time'].isoformat(),
            'end_time': row['end_time'].isoformat(),
            'coordinates': {'lat': row['latitude'], 'lon': row['longitude']},
            'cluster_id': int(row['event_type_cluster'])
        }
        recommendations_list.append(recommendation)

    # Convert the list of recommendations to a JSON-formatted string
    return json.dumps(recommendations_list, indent=2)

# --------------------
# Step 4: Example Usage
# --------------------

# Example input event
input_event = {
    'event_name': 'Stone Street Pedestrian Mall',
    'event_desc': 'Street Market',
    'event_type': 'Street Event',
    'start_time': datetime(2023, 5, 15, 11, 0),
    'end_time': datetime(2023, 11, 5, 22, 0),
    'coordinates': {'lat': 40.7063239, 'lon': -74.01122079999999}
}

# Generate recommendations
recommendations_json = recommend_similar_events(input_event, event_data)

# Display recommendations
print("Recommendations for:", input_event['event_name'])
print(recommendations_json)


