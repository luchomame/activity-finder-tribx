// src/components/ListView.jsx
import React from "react";

const ListView = ({ events, onEventClick }) => (
  <div className="list-view">
    {events.map((event, index) => (
      <div
        key={index}
        className="list-item"
        onClick={() => onEventClick(event)}
      >
        <h3>{event.properties.eventName}</h3>
        <p>{event.properties.description}</p>
        <p>{new Date(event.properties.startTime).toLocaleString()}</p>
      </div>
    ))}
  </div>
);

export default ListView;
