// src/App.jsx
import React from "react";
import MapComponent from "./components/MapComponent";
import ClustMap from "./components/ClustMap";

const App = () => {
  return (
    <div className="App" style={{ width: "100%", height: "100vh" }}>
      <MapComponent />
      {/* <ClustMap /> */}
    </div>
  );
};

export default App;
