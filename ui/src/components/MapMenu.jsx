// src/FilterMenu.jsx
import React from "react";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import {
  faBars,
  faStar,
  faCog,
  faUmbrella,
} from "@fortawesome/free-solid-svg-icons";

const MapMenu = ({ onToggle, showFilters, toggleRain, isRaining }) => {
  return (
    <div
      style={{
        position: "absolute",
        top: 20,
        left: 20,
        zIndex: 3,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        gap: 10,
      }}
    >
      {!showFilters && (
        <>
          <button
            onClick={onToggle}
            style={{ background: "none", border: "none", cursor: "pointer" }}
          >
            <FontAwesomeIcon
              icon={faBars}
              style={{ fontSize: 24, color: "#333" }}
            />
          </button>
          <button
            style={{
              background: "none",
              border: "none",
              cursor: "pointer",
            }}
          >
            <FontAwesomeIcon
              icon={faStar}
              style={{ fontSize: 24, color: "#333" }}
            />
          </button>
          <button
            style={{
              background: "none",
              border: "none",
              cursor: "pointer",
            }}
          >
            <FontAwesomeIcon
              icon={faCog}
              style={{ fontSize: 24, color: "#333" }}
            />
          </button>

          {/*  toggle Rain!! */}
          <button
            onClick={toggleRain}
            style={{
              background: "none",
              border: "none",
              cursor: "pointer",
            }}
          >
            <FontAwesomeIcon
              icon={faUmbrella}
              style={{ fontSize: 24, color: isRaining ? "#0077b6" : "#333" }}
              title={isRaining ? "Stop Rain" : "Start Rain"}
            />
          </button>
        </>
      )}
    </div>
  );
};

export default MapMenu;
