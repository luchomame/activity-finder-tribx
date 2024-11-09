import React, { useEffect, useRef, useState } from "react";
import mapboxgl from "mapbox-gl";
import { seedData } from "../data";
import Sidebar from "./Sidebar";
import MapMenu from "./MapMenu";
import * as turf from "@turf/turf";
import "mapbox-gl/dist/mapbox-gl.css";
import "../css/rain.css";
import "../css/mapComponent.css";

// couldn't get .env to work. react requires one thing, vie the other. driving me fucking nuts.
mapboxgl.accessToken =
  "pk.eyJ1IjoibHVjaG9tYW1lIiwiYSI6ImNtMzh1aDhzODBrOGgyam45NGxkMG1sNXUifQ.cWyumaMAvhuPX18bmkkWpQ";

const MapComponent = () => {
  const mapContainerRef = useRef(null);
  // all the filters
  const [showFilters, setShowFilters] = useState(false);
  const [selectedType, setSelectedType] = useState("All");
  const [selectedDate, setSelectedDate] = useState("");
  const [maxDistance, setMaxDistance] = useState(10);
  const [selectedWeather, setSelectedWeather] = useState("All");
  // adding rain animation
  const [showRain, setShowRain] = useState(true);

  // toggle filters
  const toggleFilters = () => setShowFilters((prev) => !prev);

  const clearFilters = () => {
    setSelectedType("All");
    setSelectedDate("");
    setMaxDistance(10);
    setSelectedWeather("All");
  };

  const userPosition = [-0.1, 51.504]; //longitude, latitude cause mapbox is weird
  const [map, setMap] = useState(null);
  const [markers, setMarkers] = useState([]);

  // rain toggle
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
  // map init, user marker placement, and rain effect
  useEffect(() => {
    const initializeMap = () => {
      const mapInstance = new mapboxgl.Map({
        container: mapContainerRef.current,
        style: "mapbox://styles/mapbox/streets-v11",
        center: userPosition,
        zoom: 12,
      });

      // user loc!
      const userMarker = new mapboxgl.Marker({
        color: "#ff0000",
      })
        .setLngLat(userPosition)
        .setPopup(new mapboxgl.Popup().setHTML("<h3>Your Location</h3>"))
        .addTo(mapInstance);

      setMap(mapInstance);

      // clean up on unmount
      return () => mapInstance.remove();
    };

    initializeMap();
  }, []);

  // RAIN effect
  useEffect(() => {
    if (showRain) makeItRain();
  }, [showRain]);

  // filter markers based on user inputs
  useEffect(() => {
    if (!map) return;

    // remove existing markers
    markers.forEach((marker) => marker.remove());
    const newMarkers = [];

    seedData.forEach((event) => {
      // calculate distance between user and event
      // NEED TO FLIP!!!!!!!!!!!!!!!!!! mapbox flip sit
      const coords = [event.coordinates[1], event.coordinates[0]];
      const from = turf.point(userPosition);
      const to = turf.point(coords);
      const distance = turf.distance(from, to, { units: "miles" });

      // filter data based on inputs
      if (
        distance <= maxDistance &&
        (selectedType === "All" || event.eventType === selectedType) &&
        (selectedWeather === "All" || event.weather === selectedWeather) &&
        (!selectedDate ||
          new Date(event.startTime).toDateString() ===
            new Date(selectedDate).toDateString())
      ) {
        // filtered markers
        const marker = new mapboxgl.Marker()
          .setLngLat(coords)
          .setPopup(
            new mapboxgl.Popup({ offset: 25 }).setHTML(`
              <h3>${event.eventName}</h3>
              <p><strong>Type:</strong> ${event.eventType}</p>
              <p><strong>Description:</strong> ${event.description}</p>
              <p><strong>Start Time:</strong> ${event.startTime}</p>
              <p><strong>End Time:</strong> ${event.endTime}</p>
              <p><strong>Weather:</strong> ${event.weather}</p>
              <p><strong>Distance:</strong> ${distance.toFixed(2)} miles</p>
            `)
          )
          .addTo(map);

        marker.getElement().addEventListener("mouseenter", () => {
          map.getCanvas().style.cursor = "pointer";
        });
        marker.getElement().addEventListener("mouseleave", () => {
          map.getCanvas().style.cursor = "";
        });

        newMarkers.push(marker);
      }
    });

    setMarkers(newMarkers);
  }, [map, maxDistance, selectedType, selectedDate, selectedWeather]);

  return (
    <div style={{ position: "relative", width: "100%", height: "100vh" }}>
      {showRain && (
        <>
          <div
            className="rain-overlay"
            style={{ display: showRain ? "block" : "none" }}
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
        style={{
          flexGrow: 1,
          transition: "margin-left 0.3s ease", // Smooth transition effect
          marginLeft: showFilters ? "250px" : "0", // Shift map to the right when sidebar is open
          height: "100vh",
          width: "100%",
        }}
      ></div>
    </div>
  );
};

export default MapComponent;
