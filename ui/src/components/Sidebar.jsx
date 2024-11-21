// src/components/Sidebar.jsx
import React, { useEffect, useRef, useState } from "react";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faTimes } from "@fortawesome/free-solid-svg-icons";
import { fetchEventCategories } from "../utils/routes.js";
import "../css/Sidebar.css";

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
  const sidebarRef = useRef(null);
  const [categories, setCategories] = useState([]);

  // fetch categories on mount
  useEffect(() => {
    const loadCategories = async () => {
      try {
        const data = await fetchEventCategories();
        const categoryNames = data.map((item) => item.category);
        setCategories(categoryNames);
      } catch (error) {
        console.error("Error loading event categories:", error);
      }
    };

    loadCategories();
  }, []); // leave this empty so it only runs once and doesn't have any dependencies

  // handle clicks outside the sidebar
  useEffect(() => {
    const handleClickOutside = (e) => {
      if (sidebarRef.current && !sidebarRef.current.contains(e.target)) {
        toggleFilters();
      }
    };

    if (showFilters) {
      document.addEventListener("mousedown", handleClickOutside);
    } else {
      document.removeEventListener("mousedown", handleClickOutside);
    }

    // cleanup
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, [showFilters, toggleFilters]);

  return (
    <div ref={sidebarRef} className={`sidebar ${showFilters ? "open" : ""}`}>
      {/* Close button */}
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
        <FontAwesomeIcon icon={faTimes} className="icon" />
      </button>

      {/* Filter content */}
      {showFilters && (
        <div>
          <h3>Filters</h3>
          <label>Event Type:</label>
          <select
            className="filter-select"
            value={selectedType}
            onChange={(e) => setSelectedType(e.target.value)}
          >
            <option value="All">All</option>
            {categories.map((category) => (
              <option key={category} value={category}>
                {category}
              </option>
            ))}
          </select>

          <label>Date:</label>
          <input
            className="date-input"
            type="date"
            value={selectedDate.split("T")[0]}
            onChange={(e) => setSelectedDate(e.target.value)}
          />

          <label>Max Distance (mi):</label>
          <select
            value={maxDistance}
            onChange={(e) => setMaxDistance(Number(e.target.value))}
            className="filter-select"
          >
            <option value="30">None</option>
            <option value="5">5 miles</option>
            <option value="10">10 miles</option>
            <option value="25">25 miles</option>
            <option value="50">50 miles</option>
            <option value="100">100 miles</option>
          </select>

          <label>Forecasted Weather:</label>
          <select
            value={selectedWeather}
            onChange={(e) => setSelectedWeather(e.target.value)}
            className="filter-select"
          >
            <option value="All">All</option>
            <option value="Sunny">Sunny</option>
            <option value="Rainy">Rainy</option>
            <option value="Cloudy">Cloudy</option>
            <option value="Windy">Windy</option>
          </select>

          <button onClick={clearFilters} className="clear-filters-button">
            Clear Filters
          </button>
        </div>
      )}
    </div>
  );
};

export default Sidebar;
