export function esDescendiente(obj, ancestro) {
  if (!ancestro) return false;
  for (let n = obj; n; n = n.parent) if (n === ancestro) return true;
  return false;
}

// Luminancia relativa de un color lineal de three.js.
export function luminancia(c) {
  return 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b;
}
