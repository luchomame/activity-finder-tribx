// src/Sidebar.jsx
import React from "react";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faTimes } from "@fortawesome/free-solid-svg-icons";

const Sidebar = ({
  showFilters,
  toggleFilters,
  selectedType,
  setSelectedType,
  selectedDate,
  setSelectedDate,
  maxDistance,
  setMaxDistance,
  selectedWeather,
  setSelectedWeather,
  clearFilters,
}) => {
  return (
    <div
      style={{
        position: "absolute",
        top: 0,
        left: 0,
        width: showFilters ? "250px" : "0", // "toggle" sidebar
        height: "100%",
        backgroundColor: "rgba(255, 255, 255, 0.9)",
        padding: showFilters ? "30px 20px 20px 20px" : "0",
        overflow: "hidden",
        zIndex: 2,
        transition: "width 0.3s ease", // open/close transition
        boxShadow: showFilters ? "2px 0 5px rgba(0,0,0,0.3)" : "none",
      }}
    >
      {/* close button */}
      <button
        onClick={toggleFilters}
        style={{
          background: "none",
          border: "none",
          position: "absolute",
          top: 20,
          right: 20,
          cursor: "pointer",
        }}
      >
        <FontAwesomeIcon
          icon={faTimes}
          style={{ fontSize: 24, color: "#333" }}
        />
      </button>

      {/* Filter content */}
      {showFilters && (
        <div>
          <h3>Filters</h3>
          <label>Event Type:</label>
          <select
            value={selectedType}
            onChange={(e) => setSelectedType(e.target.value)}
            style={{ display: "block", marginBottom: "10px", width: "100%" }}
          >
            <option value="All">All</option>
            <option value="Outdoor">Outdoor</option>
            <option value="Indoor">Indoor</option>
          </select>

          <label>Date:</label>
          <input
            type="date"
            value={selectedDate}
            onChange={(e) => setSelectedDate(e.target.value)}
            style={{ display: "block", marginBottom: "10px", width: "100%" }}
          />

          <label>Max Distance (mi):</label>
          <select
            value={maxDistance}
            onChange={(e) => setMaxDistance(Number(e.target.value))}
            style={{ display: "block", marginBottom: "10px", width: "100%" }}
          >
            <option value="5">5 miles</option>
            <option value="10">10 miles</option>
            <option value="25">25 miles</option>
            <option value="50">50 miles</option>
            <option value="100">100 miles</option>
          </select>

          {/* here for the vibes. but forecasted weather not needed */}
          <label>Forecasted Weather:</label>
          <select
            value={selectedWeather}
            onChange={(e) => setSelectedWeather(e.target.value)}
            style={{ display: "block", marginBottom: "10px", width: "100%" }}
          >
            <option value="All">All</option>
            <option value="Sunny">Sunny</option>
            <option value="Rainy">Rainy</option>
            <option value="Cloudy">Cloudy</option>
            <option value="Windy">Windy</option>
          </select>

          <button onClick={clearFilters} style={{ marginTop: "10px" }}>
            Clear Filters
          </button>
        </div>
      )}
    </div>
  );
};

export default Sidebar;
