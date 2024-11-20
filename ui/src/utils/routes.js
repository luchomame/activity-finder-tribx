// utils/routes.js
import { getBoundingBox } from "./distanceCalc.js";
import { formatGeoJSON } from "./loadData.js";

export const fetchEvents = async (boundary, userLocation, datetime) => {
  const url = new URL("http://127.0.0.1:5000/get-events");

  // convert params to JSON
  url.searchParams.append("max_distance_miles", JSON.stringify(boundary));
  url.searchParams.append("user_location", JSON.stringify(userLocation));
  url.searchParams.append("datetime", datetime);

  try {
    const response = await fetch(url);

    if (!response.ok) {
      throw new Error(`HTTP error! Status: ${response.status}`);
    }

    const data = await response.json();
    // transform coordinates to [longitude, latitude] format
    // data.events = data.events.map((event) => ({
    //   ...event,
    //   coordinates: [event.coordinates.lat, event.coordinates.lon],
    // }));

    // transform snake_case to camelCase and adjust coordinates
    data.events = data.events.map((event) => ({
      eventName: event.event_name,
      eventType: event.event_type,
      coordinates: [event.coordinates.lat, event.coordinates.lon],
      description: event.event_desc,
      startTime: new Date(event.start_time).toISOString().slice(0, 16),
      endTime: new Date(event.end_time).toISOString().slice(0, 16),
    }));

    /* assume each event has the same weather 
    weather is an object at the same level as events array 
    example
      "weather": {
        "date": "2024-11-05",
        "latitude": 51.504,
        "longitude": -0.1,
        "precipitation": 0,
        "rain": false,
        "temperature": 11.6
    }
 */

    const events = formatGeoJSON(data.events);

    // console.log(events);

    return events;
  } catch (error) {
    console.error("Error fetching events:", error);
    throw error;
  }
};

// get event categories
export const fetchEventCategories = async () => {
  const url = new URL("http://127.0.0.1:5000/get-categories");

  try {
    const response = await fetch(url);

    if (!response.ok) {
      throw new Error(`HTTP error! Status: ${response.status}`);
    }

    const data = await response.json();

    return data;
  } catch (error) {
    console.log("Error fetching categories", error);
    throw error;
  }
};

export const runDBSCAN = async (datetime, maxDistanceMiles, userLocation) => {
  const url = "http://127.0.0.1:5000/run-dbscan";

  // user location is an array, make it a dict
  userLocation = { lat: userLocation[1], lon: userLocation[0] };

  const requestBody = {
    datetime,
    max_distance_miles: maxDistanceMiles,
    user_location: userLocation,
  };

  console.log("DBSCAN Request:", requestBody);

  try {
    const response = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(requestBody),
    });

    if (!response.ok) {
      throw new Error(`HTTP error! Status: ${response.status}`);
    }

    const data = await response.json();
    // console.log("DBSCAN Results:", data);

    return data;
  } catch (error) {
    console.error("Error running DBSCAN:", error);
    throw error;
  }
};

// console.log(await fetchEventCategories());

// //////////////////////// testing ////////////////////////
// (async () => {
//   try {
//     const datetime = "2024-07-24T10:00";
//     const maxDistanceMiles = 10;
//     const userLocation = { lat: 40.7000227, lon: -73.8566087 };

//     const dbscanResults = await runDBSCAN(
//       datetime,
//       maxDistanceMiles,
//       userLocation
//     );
//     console.log("DBSCAN Test Results:", dbscanResults);
//   } catch (error) {
//     console.error("Test failed:", error);
//   }
// })();
