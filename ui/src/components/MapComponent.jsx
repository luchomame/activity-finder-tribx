import React, { useEffect, useRef, useState } from "react";
import mapboxgl from "mapbox-gl";
import { formatGeoJSON } from "../utils/loadData";
import Sidebar from "./Sidebar";
import MapMenu from "./MapMenu";
import * as turf from "@turf/turf";
import "mapbox-gl/dist/mapbox-gl.css";
import "../css/Rain.css";
import "../css/MapComponent.css";
import { initMap } from "../utils/initMap";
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

  // rain effect function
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

  // locate me button
  const locateUser = () => {
    if (map) {
      map.flyTo({
        center: userPosition,
        zoom: 14,
        essential: true, // This ensures the zoom is animated
      });
    }
  };

  ////////////////////////// Effects! //////////////////////////
  // map init and user marker placement
  useEffect(() => {
    if (!map) {
      // cleaning up code cause this goto too large
      initMap(seedData, mapContainerRef, userPosition, setMap);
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

    // update source with filtered data
    if (map.isStyleLoaded() && map.getSource("events")) {
      map.getSource("events").setData(getFilteredGeoJSON());
    }

    // update mouse cursor on hover
    map.on("mouseenter", "clusters", () => {
      map.getCanvas().style.cursor = "pointer";
    });

    map.on("mouseleave", "clusters", () => {
      map.getCanvas().style.cursor = "";
    });

    map.on("mouseenter", "unclustered-point", () => {
      map.getCanvas().style.cursor = "pointer";
    });

    map.on("mouseleave", "unclustered-point", () => {
      map.getCanvas().style.cursor = "";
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
        locateUser={locateUser}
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
