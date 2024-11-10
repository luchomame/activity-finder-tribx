// utils/routes.js
import { getBoundingBox } from "./distanceCalc.js";
import { formatGeoJSON } from "./loadData.js";

export const fetchEvents = async (boundary, userLocation, datetime) => {
  const url = new URL("http://127.0.0.1:5000/get-events");

  // convert params to JSON
  url.searchParams.append("boundary", JSON.stringify(boundary));
  url.searchParams.append("user_location", JSON.stringify(userLocation));
  url.searchParams.append("datetime", datetime);

  try {
    const response = await fetch(url);

    if (!response.ok) {
      throw new Error(`HTTP error! Status: ${response.status}`);
    }

    // Parse and return the JSON response
    const data = await response.json();
    // transform coordinates to [longitude, latitude] format
    data.events = data.events.map((event) => ({
      ...event,
      coordinates: [event.coordinates.lat, event.coordinates.lon],
    }));
    console.log("Fetched events", data.events[0].coordinates);
    return data;
  } catch (error) {
    console.error("Error fetching events:", error);
    throw error;
  }
};

const userPosition = [-0.1, 51.504]; //longitude, latitude cause mapbox is weird
// get datetime in ISO format for 2024-11-05T10:00:00
const datetime = "2024-11-05T10:00:00";

const boundingBox = getBoundingBox(userPosition, 100, true);

const formattedBoundary = boundingBox.map(([lon, lat]) => ({
  lat: lat,
  lon: lon,
}));

console.log(formattedBoundary);

const data = await fetchEvents(
  formattedBoundary,
  [userPosition[1], userPosition[0]],
  datetime
);

const events = formatGeoJSON(data.events);

console.log(events);
