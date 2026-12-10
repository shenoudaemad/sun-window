/* sun-window — solar geometry and plane-of-array model.
 *
 * One model, used by the page and checked against the Python twin (model.py)
 * and against PVGIS. Pure functions; the city data lives in cities.json.
 *
 * Method: NASA POWER monthly mean daily global horizontal irradiation ->
 * clearness index -> Erbs diffuse split -> irradiance distributed over hour
 * angle in proportion to cos(zenith) -> HDKR transposition to the tilted plane
 * -> annual plane-of-array total x performance ratio.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.SunWindow = factory();
}(this, function () {
  'use strict';

  var GSC = 1.367;      // solar constant, kW/m2
  var ALBEDO = 0.20;    // ground reflectance
  var PR = 0.80;        // performance ratio: dust and soiling, cell temperature, inverter, wiring
  var DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  var MIDDAY = [17, 47, 75, 105, 135, 162, 198, 228, 258, 288, 318, 344];

  function rad(d) { return d * Math.PI / 180; }
  function deg(r) { return r * 180 / Math.PI; }

  function declination(n) { return 23.45 * Math.sin(rad(360 * (284 + n) / 365)); }

  function dayLength(lat, dec) {
    var c = -Math.tan(rad(lat)) * Math.tan(rad(dec));
    c = Math.max(-1, Math.min(1, c));
    return 2 * deg(Math.acos(c)) / 15;
  }

  function h0Daily(lat, dec, n) {
    var ws = rad(dayLength(lat, dec) * 7.5);
    var p = rad(lat), d = rad(dec);
    var h = (24 / Math.PI) * GSC * (1 + 0.033 * Math.cos(rad(360 * n / 365))) *
            (Math.cos(p) * Math.cos(d) * Math.sin(ws) + ws * Math.sin(p) * Math.sin(d));
    return Math.max(h, 1e-6);
  }

  function erbs(kt) {
    if (kt <= 0.22) return Math.min(1, 1 - 0.09 * kt);
    if (kt <= 0.80) return 0.9511 - 0.1604 * kt + 4.388 * kt * kt - 16.638 * Math.pow(kt, 3) + 12.336 * Math.pow(kt, 4);
    return 0.165;
  }

  // cos of the incidence angle on a surface tilted beta, facing gamma degrees from south (west positive)
  function cosIncidence(lat, dec, beta, gamma, omega) {
    var p = rad(lat), d = rad(dec), b = rad(beta), g = rad(gamma), w = rad(omega);
    return Math.sin(d) * Math.sin(p) * Math.cos(b)
         - Math.sin(d) * Math.cos(p) * Math.sin(b) * Math.cos(g)
         + Math.cos(d) * Math.cos(p) * Math.cos(b) * Math.cos(w)
         + Math.cos(d) * Math.sin(p) * Math.sin(b) * Math.cos(g) * Math.cos(w)
         + Math.cos(d) * Math.sin(b) * Math.sin(g) * Math.sin(w);
  }

  function poaDay(lat, ghi, dec, n, beta, gamma, step) {
    step = step || 1.0;
    var ws = dayLength(lat, dec) * 7.5;
    var slices = [], wsum = 0, w;
    for (w = -ws; w <= ws; w += step) {
      var cz = Math.sin(rad(lat)) * Math.sin(rad(dec)) +
               Math.cos(rad(lat)) * Math.cos(rad(dec)) * Math.cos(rad(w));
      if (cz > 0) { slices.push([w, cz]); wsum += cz; }
    }
    if (wsum <= 0) return 0;
    var kt = Math.min(1, ghi / h0Daily(lat, dec, n));
    var hd = ghi * erbs(kt), hb = ghi - hd, h0 = h0Daily(lat, dec, n);
    var ai = hb / h0;
    var f = ghi > 0 ? Math.sqrt(Math.max(0, hb / ghi)) : 0;
    var b = rad(beta), total = 0;
    for (var i = 0; i < slices.length; i++) {
      var frac = slices[i][1] / wsum, ww = slices[i][0];
      var gh = ghi * frac, bh = hb * frac, dh = hd * frac;
      var cti = cosIncidence(lat, dec, beta, gamma, ww);
      if (cti <= 0) {
        total += dh * (1 + Math.cos(b)) / 2 * (1 - ai) + gh * ALBEDO * (1 - Math.cos(b)) / 2;
        continue;
      }
      var rb = Math.min(cti / slices[i][1], 12);
      total += (bh + dh * ai) * rb
             + dh * (1 - ai) * (1 + Math.cos(b)) / 2 * (1 + f * Math.pow(Math.sin(b / 2), 3))
             + gh * ALBEDO * (1 - Math.cos(b)) / 2;
    }
    return total;
  }

  // annual plane-of-array irradiation (kWh/m2/yr) and its monthly breakdown
  function annualPoa(city, beta, gamma) {
    var poa = 0, monthly = [];
    for (var i = 0; i < 12; i++) {
      var d = poaDay(city.lat, city.ghi[i], declination(MIDDAY[i]), MIDDAY[i], beta, gamma || 0);
      monthly.push(d * DAYS[i]);
      poa += d * DAYS[i];
    }
    return { poa: poa, monthly: monthly };
  }

  function bestTilt(city) {
    var best = 0, bestY = -1;
    for (var t = 0; t <= 60; t++) {
      var y = annualPoa(city, t, 0).poa;
      if (y > bestY) { bestY = y; best = t; }
    }
    return { tilt: best, poa: bestY };
  }

  // specific yield in kWh per kWp per year, and total for a system
  function yieldFor(city, beta, kwp) {
    var a = annualPoa(city, beta, 0);
    var specific = a.poa * PR;
    return {
      specific: specific,
      kwh: specific * kwp,
      monthly: a.monthly.map(function (m) { return m * PR * kwp; }),
      poa: a.poa
    };
  }

  // Sun elevation at solar noon on the December solstice: the lowest noon sun of the year
  function winterNoonElevation(lat) { return 90 - Math.abs(lat) - 23.45; }
  function summerNoonElevation(lat) { return 90 - Math.abs(lat - 23.45); }

  // solar elevation and azimuth (deg from north, clockwise) for a given solar hour
  function sunPosition(lat, dec, solarHour) {
    var omega = (solarHour - 12) * 15;
    var p = rad(lat), d = rad(dec), w = rad(omega);
    var up = Math.sin(d) * Math.sin(p) + Math.cos(d) * Math.cos(p) * Math.cos(w);
    var east = -Math.cos(d) * Math.sin(w);
    var north = Math.sin(d) * Math.cos(p) - Math.cos(d) * Math.sin(p) * Math.cos(w);
    var az = (deg(Math.atan2(east, north)) + 360) % 360;
    return { elevation: deg(Math.asin(Math.max(-1, Math.min(1, up)))), azimuth: az };
  }

  // The December sun path across the sky, sampled hourly from 8:00 to 16:00 solar time
  function decemberPath(lat) {
    var dec = -23.45, out = [];
    for (var h = 8; h <= 16; h += 0.5) {
      var s = sunPosition(lat, dec, h);
      if (s.elevation > 0) out.push({ hour: h, elevation: s.elevation, azimuth: s.azimuth });
    }
    return out;
  }

  // Row pitch that keeps a south-facing row unshaded at winter noon:
  // panel length L, tilt beta, noon elevation alpha -> L*cos(beta) + L*sin(beta)/tan(alpha)
  function rowPitch(lat, beta, panelLength) {
    var alpha = rad(winterNoonElevation(lat));
    return panelLength * (Math.cos(rad(beta)) + Math.sin(rad(beta)) / Math.tan(alpha));
  }

  return {
    PR: PR, DAYS: DAYS, MIDDAY: MIDDAY,
    declination: declination, dayLength: dayLength, h0Daily: h0Daily, erbs: erbs,
    cosIncidence: cosIncidence, poaDay: poaDay, annualPoa: annualPoa, bestTilt: bestTilt,
    yieldFor: yieldFor, winterNoonElevation: winterNoonElevation, summerNoonElevation: summerNoonElevation,
    sunPosition: sunPosition, decemberPath: decemberPath, rowPitch: rowPitch
  };
}));
