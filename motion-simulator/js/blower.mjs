// AVC Fan Catalog 10/2017, printed p.62 (PDF p.64), BA10033_12U with bearing B.
// Manufacturer reference values at 12 V; these are not measurements on this robot.
export const CFM_TO_M3S = 0.000471947;
export const MMH2O_TO_PA = 9.80665;
export const BLOWER_SPEC = Object.freeze({
  model: 'AVC BA10033B12U', voltageV: 12, currentA: 1.55, powerW: 18.6,
  rpm: 4200, qFreeCfm: 38.68, pMaxMmH2O: 50.61,
  pMaxPa: 50.61 * MMH2O_TO_PA, massG: 180,
  // Separate supplier-label allowance for power-budget comparison, not measured inrush/max.
  supplierCurrentA: 2.4,
  sourceUrl: 'https://www.meditronik.com.pl/doc/plusik/avc-fan-catalog-10-2017.pdf#page=64',
});

// Approximate readings of curve U from the raster chart. Interior points rounded to
// 0.1 mmH2O; precision is limited by the original graph. Endpoints use the spec table.
// Linear interpolation between readings, NOT a straight line between the endpoints.
export const BLOWER_CURVE = Object.freeze([
  [0, 50.61], [5, 48.5], [10, 45.7], [15, 42.5], [20, 38.8],
  [25, 33.8], [28, 29.8], [30, 26.2], [32, 21.7], [34, 16.6],
  [36, 10.5], [38, 2.8], [38.68, 0],
].map(point => Object.freeze(point)));

/** The bracket and interpolated pressure on the 12 V catalogue curve, in CFM/mmH2O. */
export function catalogPressure(qCfm) {
  const q = Math.max(0, Math.min(BLOWER_SPEC.qFreeCfm, qCfm));
  const i = BLOWER_CURVE.findIndex((point, index) => index > 0 && q <= point[0]);
  const lower = BLOWER_CURVE[i - 1], upper = BLOWER_CURVE[i];
  const fraction = (q - lower[0]) / (upper[0] - lower[0]);
  return { lower, upper, fraction,
    pressureMmH2O: lower[1] + fraction * (upper[1] - lower[1]) };
}
