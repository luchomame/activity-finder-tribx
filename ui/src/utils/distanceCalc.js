// utils/distanceCalc.js
import * as turf from "@turf/turf";
export const getBoundingBox = (center, distance, isMiles) => {
  const options = { units: "miles" };
  if (!isMiles) {
    distance = distance * 1.60934;
    options.units = "kilometers";
  }
  const point = turf.point(center);

  const southwest = turf.destination(point, distance, -135, options).geometry
    .coordinates;
  const northwest = turf.destination(point, distance, -45, options).geometry
    .coordinates;
  const northeast = turf.destination(point, distance, 45, options).geometry
    .coordinates;
  const southeast = turf.destination(point, distance, 135, options).geometry
    .coordinates;

  return [southwest, northwest, northeast, southeast];
};
