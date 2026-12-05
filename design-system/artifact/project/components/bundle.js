/* @ds-bundle: {"format":4,"namespace":"FilthyCasual","components":[]} */
/* FILTHY CASUAL — shared UI behaviours. Plain DOM, no dependencies. */
window.FilthyCasual = (function () {
  /** Single choice in a group (sizes, swatches). Disabled items are skipped.
   *  One listener on the container (event delegation): O(1) listeners, O(k) to clear k siblings on a pick. */
  function select(container, itemSel, ariaAttr, onSelect) {
    if (!container) return function () {};
    function onClick(e) {
      var b = e.target.closest(itemSel);
      if (!b || b.disabled || !container.contains(b)) return;
      container.querySelectorAll(itemSel).forEach(function (x) { x.classList.remove('on'); x.setAttribute(ariaAttr, 'false'); });
      b.classList.add('on'); b.setAttribute(ariaAttr, 'true');
      if (onSelect) onSelect(b);
    }
    container.addEventListener('click', onClick);
    return function cleanup() { container.removeEventListener('click', onClick); };
  }
  /** On/off buttons (wishlist heart). */
  function toggle(buttons) {
    var off = [];
    Array.prototype.forEach.call(buttons, function (b) {
      function onClick() { var on = b.classList.toggle('on'); b.setAttribute('aria-pressed', on ? 'true' : 'false'); }
      b.addEventListener('click', onClick);
      off.push(function () { b.removeEventListener('click', onClick); });
    });
    return function cleanup() { off.forEach(function (f) { f(); }); };
  }
  return { select: select, toggle: toggle };
})();
