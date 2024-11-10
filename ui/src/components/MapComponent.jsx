import React, { useEffect, useRef, useState } from "react";
import mapboxgl from "mapbox-gl";
import { formatGeoJSON } from "../utils/loadData";
import Sidebar from "./Sidebar";
import MapMenu from "./MapMenu";
import * as turf from "@turf/turf";
import "mapbox-gl/dist/mapbox-gl.css";
import "../css/Rain.css";
import "../css/MapComponent.css";

// couldn't get .env to work. react requires one thing, vie the other. driving me fucking nuts.
mapboxgl.accessToken =
  "pk.eyJ1IjoibHVjaG9tYW1lIiwiYSI6ImNtMzh1aDhzODBrOGgyam45NGxkMG1sNXUifQ.cWyumaMAvhuPX18bmkkWpQ";

const MapComponent = () => {
  const mapContainerRef = useRef(null);
  const userPosition = [-0.1, 51.504]; //longitude, latitude cause mapbox is weird
  const seedData = formatGeoJSON();

  const [showFilters, setShowFilters] = useState(false);
  const [selectedType, setSelectedType] = useState("All");
  const [selectedDate, setSelectedDate] = useState("");
  const [maxDistance, setMaxDistance] = useState(10);
  const [selectedWeather, setSelectedWeather] = useState("All");
  const [showRain, setShowRain] = useState(false); // adding rain animation
  const [map, setMap] = useState(null);
  const [markers, setMarkers] = useState([]); // prob no longer needed but will refactor later

  ////////////////////////// Filters! //////////////////////////
  const toggleFilters = () => setShowFilters((prev) => !prev);

  const clearFilters = () => {
    setSelectedType("All");
    setSelectedDate("");
    setMaxDistance(10);
    setSelectedWeather("All");
  };

  ////////////////////////// Rain! //////////////////////////
  const toggleRain = () => {
    setShowRain((prev) => !prev);
    if (!showRain) {
      makeItRain();
    }
  };

  // Rain effect function
  const makeItRain = () => {
    const rainContainer = document.querySelector(".rain.front-row");
    if (rainContainer) {
      rainContainer.innerHTML = "";
      for (let i = 0; i < 100; i++) {
        const drop = document.createElement("div");
        drop.className = "drop";
        drop.style.left = `${Math.random() * 100}%`;
        drop.style.animationDelay = `${Math.random()}s`;
        rainContainer.appendChild(drop);
      }
    }
  };

  ////////////////////////// Effects! //////////////////////////
  // map init and user marker placement
  useEffect(() => {
    const initializeMap = () => {
      const mapInstance = new mapboxgl.Map({
        container: mapContainerRef.current,
        style: "mapbox://styles/mapbox/streets-v11",
        center: userPosition,
        zoom: 12,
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
              "circle-color": "#11b4da",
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

        // Unclustered point click event
        mapInstance.on("click", "unclustered-point", (e) => {
          const {
            eventName,
            eventType,
            description,
            startTime,
            endTime,
            weather,
          } = e.features[0].properties;
          const coordinates = e.features[0].geometry.coordinates.slice();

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
            `
            )
            .addTo(mapInstance);
        });

        // user marker!
        // new mapboxgl.Marker({
        //   color: "#ff0000",
        // })
        //   .setLngLat(userPosition)
        //   .setPopup(new mapboxgl.Popup().setHTML("<h3>Current Location</h3>"))
        //   .addTo(mapInstance);
      });

      setMap(mapInstance);

      return () => {
        // cleanup map on unmount
        mapInstance.remove();
      };
    };

    if (!map) {
      initializeMap();
    }
  }, [seedData]);

  // RAIN effect
  useEffect(() => {
    if (showRain) makeItRain();
  }, [showRain]);

  // TODO: need to get filtering working with above loading of data code
  // filter markers based on user inputs
  useEffect(() => {
    if (!map) return;

    const getFilteredGeoJSON = () => {
      const filteredEvents = seedData.filter((event) => {
        const coords = event.geometry.coordinates;
        const { eventType, weather, startTime } = event.properties;

        // calculate distance
        const from = turf.point(userPosition);
        const to = turf.point(coords);
        const distance = turf.distance(from, to, { units: "miles" });

        // Apply filters based on inputs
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

    // Update the GeoJSON source with filtered data
    if (map.isStyleLoaded() && map.getSource("events")) {
      map.getSource("events").setData(getFilteredGeoJSON());
    }

    map.on("mouseenter", "clusters", () => {
      map.getCanvas().style.cursor = "pointer";
    });

    map.on("mouseleave", "clusters", () => {
      map.getCanvas().style.cursor = ""; // Resets to default cursor
    });

    map.on("mouseenter", "unclustered-point", () => {
      map.getCanvas().style.cursor = "pointer";
    });

    map.on("mouseleave", "unclustered-point", () => {
      map.getCanvas().style.cursor = ""; // Resets to default cursor
    });

    return () => {
      map.off("mouseenter", "clusters");
      map.off("mouseleave", "clusters");
      map.off("mouseenter", "unclustered-point");
      map.off("mouseleave", "unclustered-point");
    };
  }, [map, maxDistance, selectedType, selectedDate, selectedWeather]);

  ////////////////////////// Rendering! //////////////////////////
  return (
    <div className="map-component-parent">
      {showRain && (
        <>
          <div
            className={`rain-overlay ${showRain ? "show" : "default"}`}
          ></div>

          <div className="rain front-row"></div>
        </>
      )}

      {/* filter menu toggle */}
      <MapMenu
        onToggle={toggleFilters}
        showFilters={showFilters}
        toggleRain={toggleRain}
        isRaining={showRain}
      />

      {/* contents of sidebar filters */}
      <Sidebar
        toggleFilters={toggleFilters}
        showFilters={showFilters}
        selectedType={selectedType}
        setSelectedType={setSelectedType}
        selectedDate={selectedDate}
        setSelectedDate={setSelectedDate}
        maxDistance={maxDistance}
        setMaxDistance={setMaxDistance}
        selectedWeather={selectedWeather}
        setSelectedWeather={setSelectedWeather}
        clearFilters={clearFilters}
      />

      {/* no transition side bar */}
      {/* <div ref={mapContainerRef} style={{ height: "100vh", width: "100%" }} /> */}

      {/* transition sidebar  */}
      <div
        ref={mapContainerRef}
        className={`map-container ${showFilters ? "shifted" : "default"}`}
      ></div>
    </div>
  );
};

export default MapComponent;
