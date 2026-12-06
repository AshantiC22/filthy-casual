import { useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router";
import { settleReturn } from "./bridge.js";

// Stripe sends the shopper back to /order/confirmed?session_id=... after paying.
// The page only celebrates once the API confirms with Stripe that the session is paid.
const box = {
  minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center", padding: 24, boxSizing: "border-box",
  background: "#0B0A09", color: "#E6D7B8", fontFamily: '"Barlow Condensed", sans-serif', textAlign: "center",
};
const h = { margin: 0, fontFamily: "Anton, Impact, sans-serif", fontWeight: 400, fontSize: 54, lineHeight: 0.95, textTransform: "uppercase" };
const p = { margin: "16px auto 28px", maxWidth: 440, fontSize: 19, fontWeight: 600, color: "#CFC3A8" };
const btn = { display: "inline-flex", alignItems: "center", height: 56, padding: "0 28px", background: "#E6D7B8", color: "#0B0A09",
  font: '800 19px/1 "Barlow Condensed", sans-serif', letterSpacing: ".08em", textTransform: "uppercase", textDecoration: "none" };

export default function OrderReturn({ children }) {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const sessionId = params.get("session_id");
  const [state, setState] = useState(sessionId ? "checking" : "ready");

  useEffect(() => {
    if (!sessionId) return undefined;
    let alive = true;
    settleReturn(sessionId)
      .then((r) => {
        if (!alive) return;
        if (r.paid) {
          setState("ready");
          navigate("/order/confirmed", { replace: true }); // drop the session id from the address bar
        } else setState("unpaid");
      })
      .catch(() => alive && setState("error"));
    return () => {
      alive = false;
    };
  }, [sessionId, navigate]);

  if (state === "ready") return children;
  if (state === "checking")
    return (
      <div style={box} role="status" aria-live="polite">
        <div><h1 style={h}>Confirming your payment</h1><p style={p}>One second. We're checking with the bank.</p></div>
      </div>
    );
  return (
    <div style={box} role="alert">
      <div>
        <h1 style={h}>{state === "unpaid" ? "Payment didn't go through" : "We couldn't confirm that payment"}</h1>
        <p style={p}>{state === "unpaid" ? "Nothing was charged. Your bag is still saved." : "If you were charged, your receipt email is on its way. Otherwise try again."}</p>
        <a href="/checkout" style={btn}>Back to checkout</a>
      </div>
    </div>
  );
}
