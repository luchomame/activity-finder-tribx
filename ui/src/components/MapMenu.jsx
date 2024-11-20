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
} from "@fortawesome/free-solid-svg-icons";
import { runDBSCAN } from "../utils/routes";
import LoadingOverlay from "./LoadingOverlay";
import "../css/MapMenu.css";

const MapMenu = ({
  onToggle,
  showFilters,
  toggleRain,
  isRaining,
  locateUser,
  selectedDate,
  maxDistance,
  userPosition,
  handleDBSCAN,
  isDBSCAN,
  resetDBSCAN,
}) => {
  const [loading, setLoading] = useState(false);

  return (
    <>
      {/* Loading animation */}
      <LoadingOverlay message="Running DBSCAN..." showOverlay={loading} />

      <div className="map-menu">
        {!showFilters && (
          <>
            <button className="menu-button" onClick={onToggle}>
              <FontAwesomeIcon icon={faBars} className="icon" />
            </button>
            <button className="menu-button">
              <FontAwesomeIcon icon={faStar} className="icon" />
            </button>
            <button className="menu-button">
              <FontAwesomeIcon className="icon" icon={faCog} />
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

            {/* Locate Me Button */}
            <div onClick={locateUser} className="locate-me-button ">
              <FontAwesomeIcon icon={faLocation} className="locate-me-icon" />
            </div>
          </>
        )}
      </div>
    </>
  );
};

export default MapMenu;
