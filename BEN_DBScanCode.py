'''
This is some DBScan code I came up with. Instead of doing a DBScan cluster on ALL of the events in a dataset, it only considers event within a pre-defined radius then
assigns clusters in that range. Full dataset json is given as the output
'''
import pandas as pd
import numpy as np
from sklearn.cluster import DBSCAN
from math import radians, sin, cos, sqrt, atan2

# Haversine distance function
def haversine_distance(coord1, coord2):
    """Calculate the Haversine distance (in miles) between two coordinates."""
    R = 3958.8  # Earth's radius in miles
    lat1, lon1 = radians(coord1[0]), radians(coord1[1])
    lat2, lon2 = radians(coord2[0]), radians(coord2[1])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat / 2)**2 + cos(lat1) * cos(lat2) * sin(dlon / 2)**2
    return 2 * R * atan2(sqrt(a), sqrt(1 - a))

# Filter events within a 5-mile radius of the user
def filter_events_by_radius(data, user_location, radius_miles=5):
    """
    Filter events within a given radius (in miles) of the user's location.
    
    Args:
        data (pd.DataFrame): DataFrame containing event data with 'latitude' and 'longitude'.
        user_location (tuple): (latitude, longitude) of the user.
        radius_miles (float): Radius in miles for filtering.
    
    Returns:
        pd.DataFrame: Filtered DataFrame of nearby events.
    """
    data['distance_from_user'] = data.apply(
        lambda row: haversine_distance((row['latitude'], row['longitude']), user_location),
        axis=1
    )
    return data[data['distance_from_user'] <= radius_miles]

# Apply DBSCAN on filtered events
def dbscan_on_filtered_events(filtered_data, eps_miles=1.0, min_samples=3):
    """
    Apply DBSCAN clustering to filtered event data based on Haversine distances.
    
    Args:
        filtered_data (pd.DataFrame): Filtered DataFrame of nearby events.
        eps_miles (float): Maximum distance for DBSCAN clustering (in miles).
        min_samples (int): Minimum number of events required to form a cluster.
    
    Returns:
        pd.DataFrame: DataFrame with DBSCAN cluster labels.
    """
    # Extract coordinates and compute the distance matrix
    coords = filtered_data[['latitude', 'longitude']].values
    n = len(coords)
    distance_matrix = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            distance_matrix[i, j] = haversine_distance(coords[i], coords[j])

    # Apply DBSCAN with a precomputed distance matrix
    dbscan = DBSCAN(eps=eps_miles, min_samples=min_samples, metric="precomputed")
    filtered_data['dbscan_cluster'] = dbscan.fit_predict(distance_matrix)

    return filtered_data

# Example usage
# Fake event data
data = pd.DataFrame({
    "latitude": [40.7128, 40.73061, 40.7359, 40.6501, 40.6782, 40.7123, 40.7023],
    "longitude": [-74.0060, -73.9352, -73.9903, -73.9496, -73.9442, -74.0100, -73.9800],
    "event_name": ["Event A", "Event B", "Event C", "Event D", "Event E", "Event F", "Event G"]
})

# User's location
user_location = (40.7128, -74.0060)  # Near Manhattan

# Step 1: Filter events within 5-mile radius
filtered_data = filter_events_by_radius(data, user_location, radius_miles=5)

# Step 2: Apply DBSCAN to the filtered events
clustered_data = dbscan_on_filtered_events(filtered_data, eps_miles=1.0, min_samples=2)

# Display the results
print(clustered_data)
