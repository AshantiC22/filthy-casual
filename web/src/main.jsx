import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App.jsx";
import { installCommerce } from "./commerce/bridge.js";
import { SHOWCASE } from "./base.js";
import "./global.css";

// Before any page mounts: compiled pages read window.FC_COMMERCE.
// The GitHub Pages demo has no API, so it gets a showcase bridge: checkout shows
// "payments are off" instead of card fields, and the other pages use their demo paths.
if (SHOWCASE) window.FC_COMMERCE = { showcase: true };
else installCommerce();

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <App />
  </StrictMode>
);
