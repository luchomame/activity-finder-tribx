import pandas as pd
import numpy as np
from sklearn.cluster import KMeans, DBSCAN
from sklearn.preprocessing import OneHotEncoder
from math import radians

# Load fake event data
events_df = pd.read_csv("fake_events.csv")

# Step 1: K-Means for Event Type and Indoor/Outdoor
# One-hot encode event_type
encoder = OneHotEncoder()
event_type_encoded = encoder.fit_transform(events_df[['event_type']]).toarray()

# Encode indoor/outdoor (binary)
events_df['indoor_outdoor_encoded'] = events_df['indoor_outdoor'].apply(lambda x: 1 if x == 'Outdoor' else 0)

# Combine encoded features for K-Means
categorical_features = np.hstack([event_type_encoded, events_df[['indoor_outdoor_encoded']].values])

# Apply K-Means
kmeans = KMeans(n_clusters=3, random_state=42)
events_df['event_type_cluster'] = kmeans.fit_predict(categorical_features)

# Step 2: Haversine Distance for DBSCAN
# Convert latitude and longitude to radians
coords = events_df[['latitude', 'longitude']].values
coords_in_radians = np.radians(coords)

# Custom function to calculate the haversine distance matrix
def haversine_distance_matrix(coords):
    """Calculates the Haversine distance matrix for geographic coordinates."""
    n = len(coords)
    distance_matrix = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            # Haversine formula
            lat1, lon1 = coords[i]
            lat2, lon2 = coords[j]
            dlat = lat2 - lat1
            dlon = lon2 - lon1
            a = np.sin(dlat / 2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2)**2
            distance_matrix[i, j] = 2 * 6371 * np.arcsin(np.sqrt(a))  # Earth's radius in kilometers
    return distance_matrix

# Compute the Haversine distance matrix
distance_matrix = haversine_distance_matrix(coords_in_radians)

# Apply DBSCAN using precomputed distance matrix
db = DBSCAN(eps=2.0, min_samples=5, metric="precomputed")
events_df['spatial_cluster'] = db.fit_predict(distance_matrix)


############ Recommend Events based on user location ####################
import numpy as np
from math import radians, sin, cos, sqrt, atan2

# Haversine function for distance calculation
def haversine_distance(coord1, coord2):
    """Calculate the Haversine distance between two coordinates (in kilometers)."""
    R = 6371  # Earth's radius in kilometers
    lat1, lon1 = radians(coord1[0]), radians(coord1[1])
    lat2, lon2 = radians(coord2[0]), radians(coord2[1])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat / 2)**2 + cos(lat1) * cos(lat2) * sin(dlon / 2)**2
    return 2 * R * atan2(sqrt(a), sqrt(1 - a))

# Recommendation function
def recommend_events(events_df, target_event_id, max_distance_km=None):
    """
    Recommend events based on clusters and optional geographic threshold.
    
    Args:
        events_df (pd.DataFrame): DataFrame containing events with cluster labels.
        target_event_id (int): Index of the target event in the DataFrame.
        max_distance_km (float): Maximum distance in kilometers for geographic filtering.
    
    Returns:
        pd.DataFrame: Recommended events.
    """
    # Get the target event's details
    target_event = events_df.iloc[target_event_id]
    target_cluster = target_event['combined_cluster']
    target_coords = (target_event['latitude'], target_event['longitude'])

    # Find events in the same cluster
    recommended = events_df[events_df['combined_cluster'] == target_cluster]

    # Apply geographic threshold if provided
    if max_distance_km is not None:
        recommended = recommended[
            recommended.apply(
                lambda row: haversine_distance(target_coords, (row['latitude'], row['longitude'])) <= max_distance_km,
                axis=1
            )
        ]

    return recommended

# Example usage
target_event_id = 0  # Index of the target event
recommendations = recommend_events(events_df, target_event_id, max_distance_km=5)  # 5 km threshold
print("Recommended Events:")
print(recommendations)


# Step 3: Combine Results
events_df['combined_cluster'] = events_df['event_type_cluster'].astype(str) + "_" + events_df['spatial_cluster'].astype(str)

# Display the first few rows of the clustered dataset
print(events_df.head())
