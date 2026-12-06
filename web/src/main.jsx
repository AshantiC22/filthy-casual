import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App.jsx";
import { installCommerce } from "./commerce/bridge.js";
import "./global.css";

installCommerce(); // before any page mounts: compiled pages read window.FC_COMMERCE

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <App />
  </StrictMode>
);
