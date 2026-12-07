// Runtime for components compiled from the design canvas (tools/web/dc2react.py).
// It reproduces the canvas runtime's contract on plain React:
//   - a DCLogic class with props, state, setState, forceUpdate and lifecycle methods
//   - renderVals() feeds the template's {{holes}}
//   - sc-for keys by index, sc-if is truthiness (same as the canvas)
//   - undefined value/checked become "" / false, null holes render as ""
import React from "react";
import { routeFor } from "./routes.js";
import { withBase } from "../base.js";

export class DCLogic {
  constructor(props) {
    this.props = props || {};
    this.state = {};
  }
  setState() {}
  forceUpdate() {}
  componentDidMount() {}
  componentDidUpdate() {}
  componentWillUnmount() {}
  renderVals() {
    return {};
  }
}

/**
 * Wrap a DCLogic class + compiled template in a React class component.
 * The host owns the state, so setState batches and orders exactly like React's;
 * the logic object reads this.props / this.state, which the host syncs before render.
 */
export function dcComponent(Logic, render, name, defaults = {}) {
  class Host extends React.Component {
    constructor(props) {
      super(props);
      const merged = { ...defaults, ...props };
      const logic = new Logic(merged);
      logic.props = merged;
      logic.setState = (update, cb) => this.setState(update, cb);
      logic.forceUpdate = (cb) => this.forceUpdate(cb);
      this.logic = logic;
      this.state = logic.state || {};
    }
    componentDidMount() {
      this.logic.componentDidMount && this.logic.componentDidMount();
    }
    componentDidUpdate(prevProps, prevState) {
      this.logic.componentDidUpdate && this.logic.componentDidUpdate({ ...defaults, ...prevProps }, prevState);
    }
    componentWillUnmount() {
      this.logic.componentWillUnmount && this.logic.componentWillUnmount();
    }
    render() {
      const logic = this.logic;
      logic.props = { ...defaults, ...this.props };
      logic.state = this.state;
      const v = logic.renderVals() || {};
      return (
        <div data-dc={name} style={{ display: "contents" }}>
          {render(v)}
        </div>
      );
    }
  }
  Host.displayName = name;
  return Host;
}

/** Hole -> string, the canvas way: null/undefined render as "". */
export const __s = (x) => (x == null ? "" : String(x));

/** sc-for: anything that isn't an array renders nothing. */
export const __list = (x) => (Array.isArray(x) ? x : []);

/** value/checked holes: undefined means "" / false, so inputs stay controlled. */
export const __val = (x, kind) => (x === undefined ? (kind === "checked" ? false : "") : x);

/** A whole style="{{x}}" hole: CSS text -> React style object. */
export function __style(x) {
  if (!x) return undefined;
  if (typeof x === "object") return x;
  const out = {};
  for (const decl of String(x).split(";")) {
    const i = decl.indexOf(":");
    if (i < 0) continue;
    const k = decl.slice(0, i).trim();
    const v = decl.slice(i + 1).trim();
    if (!k) continue;
    const key = k.startsWith("--") ? k : k.replace(/^-(webkit|moz|ms)-/, (m, p) => (p === "ms" ? "ms-" : p + "-")).replace(/-([a-z])/g, (m, c) => c.toUpperCase()).replace(/^(webkit|moz)/, (m) => m[0].toUpperCase() + m.slice(1));
    out[key] = v;
  }
  return out;
}

/** Canvas links ("ProductPage.dc.html", "ShopPageMobile.dc.html") -> site routes, under the site's base path. */
export const __href = (x) => withBase(routeFor(x));
