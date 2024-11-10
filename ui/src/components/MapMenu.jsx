// src/MapMenu.jsx
import React from "react";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import {
  faBars,
  faStar,
  faCog,
  faUmbrella,
} from "@fortawesome/free-solid-svg-icons";
import "../css/MapMenu.css";

const MapMenu = ({ onToggle, showFilters, toggleRain, isRaining }) => {
  return (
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
        </>
      )}
    </div>
  );
};

export default MapMenu;
