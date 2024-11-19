import React, { useEffect, useRef, useState } from "react";
import mapboxgl from "mapbox-gl";
import { formatGeoJSON } from "../utils/loadData";
import { fetchEvents } from "../utils/routes";
import Sidebar from "./Sidebar";
import MapMenu from "./MapMenu";
import "mapbox-gl/dist/mapbox-gl.css";
import "../css/Rain.css";
import "../css/MapComponent.css";
import { initMap, getFilteredGeoJSON } from "../utils/mapLogic";

// couldn't get .env to work. react requires one thing, vite the other. driving me fucking nuts.
mapboxgl.accessToken =
  "pk.eyJ1IjoibHVjaG9tYW1lIiwiYSI6ImNtMzh1aDhzODBrOGgyam45NGxkMG1sNXUifQ.cWyumaMAvhuPX18bmkkWpQ";

const userPosition = [-73.8566087, 40.7000227]; //longitude, latitude cause mapbox is weird
const defaultDate = "2023-07-24T10:00";
const defaultDistance = 100;
const seedData = await fetchEvents(
  defaultDistance,
  { lat: userPosition[1], lon: userPosition[0] },
  defaultDate
);

const MapComponent = () => {
  const mapContainerRef = useRef(null);
  // const userPosition = [-0.1, 51.504]; //longitude, latitude cause mapbox is weird
  const [showFilters, setShowFilters] = useState(false);
  const [selectedType, setSelectedType] = useState("All");
  const [selectedDate, setSelectedDate] = useState(defaultDate);
  const [maxDistance, setMaxDistance] = useState(defaultDistance);
  const [selectedWeather, setSelectedWeather] = useState("All");
  const [showRain, setShowRain] = useState(true); // adding rain animation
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

  // filter markers based on user inputs
  useEffect(() => {
    if (!map) return;

    const filteredJson = getFilteredGeoJSON(
      seedData,
      maxDistance,
      selectedType,
      selectedWeather,
      selectedDate,
      userPosition
    );

    // update source with filtered data
    if (map.isStyleLoaded() && map.getSource("events")) {
      map.getSource("events").setData(filteredJson);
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
