// utils/loadData.js
import { seedData } from "../data.js";

export const formatGeoJSON = () => {
  return seedData.map((event) => ({
    type: "Feature",
    geometry: {
      type: "Point",
      coordinates: [event.coordinates[1], event.coordinates[0]], // longitude, latitude for mapbox
    },
    properties: {
      eventName: event.eventName,
      eventType: event.eventType,
      description: event.description,
      startTime: event.startTime,
      endTime: event.endTime,
      weather: event.weather,
    },
  }));
};
