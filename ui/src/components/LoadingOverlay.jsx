// src/components/LoadingOverlay.jsx
import React from "react";
import "../css/LoadingOverlay.css";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faMap } from "@fortawesome/free-solid-svg-icons";

const LoadingOverlay = ({ message, showOverlay, mapInit = false }) => {
  if (mapInit) {
    return (
      showOverlay && (
        <div className="loading-overlay">
          <div className="map-icon">
            <FontAwesomeIcon icon={faMap} className="map-icon-svg" />

            <div className="pin pin1"></div>
            <div className="pin pin2"></div>
            <div className="pin pin3"></div>
          </div>
          <p className="loading-text">{message || "Loading..."}</p>
        </div>
      )
    );
  } else {
    return (
      showOverlay && ( // only show the overlay if showOverlay is true
        <div className="loading-overlay">
          <div className="loading-spinner"></div>
          <p className="loading-text">{message || "Loading..."}</p>
        </div>
      )
    );
  }
};

export default LoadingOverlay;
