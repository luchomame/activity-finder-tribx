import React from "react";
import "../css/EventSlider.css";
import mapboxgl from "mapbox-gl";

const EventSlider = ({ map, events, showSlider, toggleSlider }) => {
  // fly to event on click
  const handleEventClick = (event) => {
    if (map) {
      console.log(event);
      map.flyTo({
        center: event.geometry.coordinates,
        zoom: 20,
        essential: true,
      });
    }
  };

  return (
    <div>
      {/* Sliding Panel */}
      {showSlider && (
        <div className="slider-panel">
          <ul className="event-list">
            {events.map((event, index) => (
              <li
                key={index}
                className="event-item"
                onClick={() => handleEventClick(event)}
              >
                <h4>{event.properties.eventName}</h4>
                <p>
                  <strong>Start:</strong> {event.properties.startTime}
                </p>
                <p>
                  <strong>End:</strong> {event.properties.endTime}
                </p>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Toggle Button
      <button onClick={toggleSlider}>
        <FontAwesomeIcon icon={faList} />
      </button> */}
    </div>
  );
};

export default EventSlider;
