// src/components/MapComponent.jsx
import React, { useEffect, useRef, useState } from "react";
import mapboxgl from "mapbox-gl";
import { formatGeoJSON } from "../utils/loadData";
import { fetchEvents, runDBSCAN } from "../utils/routes";
import Sidebar from "./Sidebar";
import MapMenu from "./MapMenu";
import "mapbox-gl/dist/mapbox-gl.css";
import "../css/Rain.css";
import "../css/MapComponent.css";
import { initMap, getFilteredGeoJSON } from "../utils/mapLogic";
import LoadingOverlay from "./LoadingOverlay";

// couldn't get .env to work. react requires one thing, vite the other. driving me fucking nuts.
mapboxgl.accessToken =
  "pk.eyJ1IjoibHVjaG9tYW1lIiwiYSI6ImNtMzh1aDhzODBrOGgyam45NGxkMG1sNXUifQ.cWyumaMAvhuPX18bmkkWpQ";

const USERPOSITION = [-73.8566087, 40.7000227]; //longitude, latitude cause mapbox is weird
const DEFAULTDATE = "2023-07-24T10:00";
const MAXDISTANCE = 100;

const MapComponent = () => {
  const mapContainerRef = useRef(null);
  // const userPosition = [-0.1, 51.504]; //longitude, latitude cause mapbox is weird
  const [showFilters, setShowFilters] = useState(false);
  const [selectedType, setSelectedType] = useState("All");
  const [selectedDate, setSelectedDate] = useState(DEFAULTDATE);
  const [maxDistance, setMaxDistance] = useState(MAXDISTANCE);
  const [selectedWeather, setSelectedWeather] = useState("All");
  const [showRain, setShowRain] = useState(false); // adding rain animation
  const [map, setMap] = useState(null);
  const [loading, setLoading] = useState(false);
  const [seedData, setSeedData] = useState([]);
  const [isDBSCAN, setIsDBSCAN] = useState(false);

  ////////////////////////// Fetch Data! //////////////////////////
  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const data = await fetchEvents(
          MAXDISTANCE,
          { lat: USERPOSITION[1], lon: USERPOSITION[0] },
          DEFAULTDATE
        );
        setSeedData(data);
      } catch (error) {
        console.error("Error fetching events:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []); // don't make it dependent on anything. this will be called only once on mount

  ////////////////////////// DBSCAN //////////////////////////
  const handleDBSCAN = async () => {
    try {
      setLoading(true);
      // always setting to max distance. can filter via UI
      const result = await runDBSCAN(selectedDate, MAXDISTANCE, USERPOSITION);
      setSeedData(result);
      setIsDBSCAN(true);
    } catch (error) {
      console.error("Error running DBSCAN:", error);
    } finally {
      setLoading(false);
    }
  };

  // adding this to reset data if not DBSCAN
  const resetMarkers = () => {
    setIsDBSCAN(false); // Disable DBSCAN mode
  };

  // reset markers if not DBSCAN
  useEffect(() => {
    if (!isDBSCAN) {
      // reset clusterID in markers
      const updatedData = seedData.map((feature) => ({
        ...feature,
        properties: {
          ...feature.properties,
          clusterId: null,
        },
      }));

      setSeedData(updatedData);
    }
  }, [isDBSCAN]);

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

  // RAIN effect
  useEffect(() => {
    if (showRain) makeItRain();
  }, [showRain]);

  // locate me button
  const locateUser = () => {
    if (map) {
      map.flyTo({
        center: USERPOSITION,
        zoom: 14,
        essential: true, // This ensures the zoom is animated
      });
    }
  };

  ////////////////////////// Map Initialization //////////////////////////
  // map init and user marker placement
  useEffect(() => {
    if (!map) {
      initMap(seedData, mapContainerRef, USERPOSITION, setMap);
    } else if (seedData.length > 0) {
      // adding this to prevent duplicate map layers.
      // Essentially, the !map check above won't update the map if seed data changes.
      // need to just update the data source instead of re-adding the whole thing.
      if (map.isStyleLoaded() && map.getSource("events")) {
        map.getSource("events").setData({
          type: "FeatureCollection",
          features: seedData,
        });
      }
    }
  }, [seedData]);

  ////////////////////////// Filtering Data //////////////////////////
  useEffect(() => {
    if (!map) return;
    console.log(seedData);
    const filteredJson = getFilteredGeoJSON(
      seedData,
      maxDistance,
      selectedType,
      selectedWeather,
      selectedDate,
      USERPOSITION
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
    <>
      <LoadingOverlay
        message="Loading map..."
        showOverlay={loading}
        mapInit={true}
      />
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
          selectedDate={selectedDate}
          maxDistance={maxDistance}
          userPosition={USERPOSITION}
          handleDBSCAN={handleDBSCAN}
          isDBSCAN={isDBSCAN}
          resetDBSCAN={resetMarkers}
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
    </>
  );
};

export default MapComponent;
