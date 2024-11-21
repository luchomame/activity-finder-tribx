// src/components/MapMenu.jsx
import React, { useState } from "react";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import {
  faBars,
  faStar,
  faCog,
  faUmbrella,
  faLocation,
  faUsersRectangle,
  faList,
} from "@fortawesome/free-solid-svg-icons";
import LoadingOverlay from "./LoadingOverlay";
import "../css/MapMenu.css";

const MapMenu = ({
  onFilterToggle,
  showFilters,
  toggleRain,
  isRaining,
  locateUser,
  handleDBSCAN,
  isDBSCAN,
  resetDBSCAN,
  toggleSlider,
}) => {
  const [loading, setLoading] = useState(false);

  return (
    <>
      {/* Loading animation */}
      <LoadingOverlay message="Running DBSCAN..." showOverlay={loading} />

      <div className="map-menu">
        {!showFilters && (
          <>
            <button className="menu-button" onClick={onFilterToggle}>
              <FontAwesomeIcon
                icon={faBars}
                className="icon"
                title="Show Filters"
              />
            </button>
            <button className="menu-button">
              <FontAwesomeIcon
                icon={faStar}
                className="icon"
                title="Favorites"
              />
            </button>
            <button className="menu-button">
              <FontAwesomeIcon className="icon" icon={faCog} title="Settings" />
            </button>

            {/*  toggle Rain!! */}
            <button onClick={toggleRain} className="menu-button">
              {" "}
              <FontAwesomeIcon
                icon={faUmbrella}
                className={`icon ${isRaining ? "selected" : ""}`}
                title={isRaining ? "Stop Rain" : "Start Rain"}
              />
            </button>
            <button
              onClick={!isDBSCAN ? handleDBSCAN : resetDBSCAN}
              className="menu-button"
            >
              <FontAwesomeIcon
                className={`icon ? ${isDBSCAN ? "selected" : ""}`}
                icon={faUsersRectangle}
                title="Run DBScan"
              />
            </button>
          </>
        )}

        {/* Slider Button */}
        <div onClick={toggleSlider} className="slider-button">
          <FontAwesomeIcon icon={faList} className="locate-me-icon" />
        </div>

        {/* Locate Me Button */}
        <div onClick={locateUser} className="locate-me-button">
          <FontAwesomeIcon icon={faLocation} className="locate-me-icon" />
        </div>
      </div>
    </>
  );
};

export default MapMenu;
