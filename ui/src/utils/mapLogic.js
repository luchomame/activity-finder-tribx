// utils/initMap.js
import mapboxgl from "mapbox-gl";
import "mapbox-gl/dist/mapbox-gl.css";
import * as turf from "@turf/turf";

export const initMap = (seedData, mapContainerRef, userPosition, setMap) => {
  // console.log("initMap seedData", seedData);
  const mapInstance = new mapboxgl.Map({
    container: mapContainerRef.current,
    style: "mapbox://styles/mapbox/streets-v11",
    center: userPosition,
    zoom: 12,
    attributionControl: false,
  });
  mapInstance.on("load", () => {
    const geojsonData = {
      type: "FeatureCollection",
      features: seedData,
    };
    // was getting too many webGl contexts made. so adding this check to prevent that.
    // will revisit later to see if it's still needed.
    if (!mapInstance.getSource("events")) {
      mapInstance.addSource("events", {
        type: "geojson",
        data: geojsonData,
        cluster: true,
        clusterMaxZoom: 14,
        clusterRadius: 50,
      });
    }

    if (!mapInstance.getLayer("clusters")) {
      mapInstance.addLayer({
        id: "clusters",
        type: "circle",
        source: "events",
        filter: ["has", "point_count"],
        paint: {
          "circle-color": [
            "step",
            ["get", "point_count"],
            "#51bbd6",
            100,
            "#f1f075",
            750,
            "#f28cb1",
          ],
          "circle-radius": [
            "step",
            ["get", "point_count"],
            20,
            100,
            30,
            750,
            40,
          ],
        },
      });
    }

    if (!mapInstance.getLayer("cluster-count")) {
      mapInstance.addLayer({
        id: "cluster-count",
        type: "symbol",
        source: "events",
        filter: ["has", "point_count"],
        layout: {
          "text-field": "{point_count_abbreviated}",
          "text-font": ["DIN Offc Pro Medium", "Arial Unicode MS Bold"],
          "text-size": 12,
        },
      });
    }

    if (!mapInstance.getLayer("unclustered-point")) {
      mapInstance.addLayer({
        id: "unclustered-point",
        type: "circle",
        source: "events",
        filter: ["!", ["has", "point_count"]],
        paint: {
          "circle-color": [
            "match",
            ["get", "clusterId"], // get the clusterId property
            1,
            "#FF5733", // cluster 1 -> Red
            2,
            "#33FF57", // cluster 2 -> Green
            3,
            "#3357FF", // cluster 3 -> Blue
            4,
            "#FF33A1", // cluster 4 -> Pink
            "#11b4da", // default (unclustered) -> Gray
          ],
          "circle-radius": 8,
          "circle-stroke-width": 1,
          "circle-stroke-color": "#fff",
        },
      });
    }

    // cluster click event
    mapInstance.on("click", "clusters", (e) => {
      const features = mapInstance.queryRenderedFeatures(e.point, {
        layers: ["clusters"],
      });
      const clusterId = features[0].properties.cluster_id;
      mapInstance
        .getSource("events")
        .getClusterExpansionZoom(clusterId, (err, zoom) => {
          if (err) return;
          mapInstance.easeTo({
            center: features[0].geometry.coordinates,
            zoom,
          });
        });
    });

    // single event point click event
    mapInstance.on("click", "unclustered-point", (e) => {
      const {
        eventName,
        eventType,
        description,
        startTime,
        endTime,
        weather,
        clusterId,
      } = e.features[0].properties;
      const coordinates = e.features[0].geometry.coordinates.slice();
      const clusterIdHTML = clusterId
        ? `<p><strong>Cluster ID:</strong> ${clusterId}</p>`
        : "";

      new mapboxgl.Popup()
        .setLngLat(coordinates)
        .setHTML(
          `
            <h3>${eventName}</h3>
            <p><strong>Type:</strong> ${eventType}</p>
            <p><strong>Description:</strong> ${description}</p>
            <p><strong>Start Time:</strong> ${startTime}</p>
            <p><strong>End Time:</strong> ${endTime}</p>
            <p><strong>Weather:</strong> ${weather}</p>
            <p><strong>Distance:</strong> ${turf
              .distance(turf.point(userPosition), turf.point(coordinates), {
                units: "miles",
              })
              .toFixed(2)
              .toString()} miles</p>
            ${clusterIdHTML}

          `
        )
        .addTo(mapInstance);
    });

    // user marker!
    const userMarker = new mapboxgl.Marker({ color: "#ff0000" })
      .setLngLat(userPosition)
      .setPopup(new mapboxgl.Popup().setHTML("<h3>Your Location</h3>"))
      .addTo(mapInstance);

    // show or hide the user marker based on zoom level
    mapInstance.on("zoom", () => {
      if (mapInstance.getZoom() < 10) {
        userMarker.getElement().style.display = "none";
      } else {
        userMarker.getElement().style.display = "block";
      }
    });
  });

  setMap(mapInstance);

  return () => {
    // cleanup map on unmount
    mapInstance.remove();
  };
};

export const getFilteredGeoJSON = (
  seedData,
  maxDistance,
  selectedType,
  selectedWeather,
  selectedDate,
  userPosition
) => {
  const filteredEvents = seedData.filter((event) => {
    const coords = event.geometry.coordinates;
    const { eventType, weather, startTime } = event.properties;

    // calculate distance
    const from = turf.point(userPosition);
    const to = turf.point(coords);
    const distance = turf.distance(from, to, { units: "miles" });

    // apply filters
    return (
      distance <= maxDistance &&
      (selectedType === "All" || eventType === selectedType) &&
      (selectedWeather === "All" || weather === selectedWeather) &&
      (!selectedDate ||
        new Date(startTime).toDateString() ===
          new Date(selectedDate).toDateString())
    );
  });

  return {
    type: "FeatureCollection",
    features: filteredEvents,
  };
};
