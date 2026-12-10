#!/usr/bin/env python3
"""sun-window reference model.

Plane-of-array irradiation and PV yield for a fixed-tilt array, from NASA POWER
monthly climatology (2001-2020). Pure Python standard library, no dependencies.

Method
  1. Monthly mean daily global horizontal irradiation H (kWh/m2/day) from POWER.
  2. Representative day per month; daily extraterrestrial H0 (Duffie & Beckman).
  3. Clearness index Kt = H/H0; Erbs (daily) diffuse fraction -> beam/diffuse split.
  4. Within the day, irradiance is distributed over hour angle in proportion to
     cos(zenith) (a standard clear-sky shape assumption).
  5. Transposition to the tilted plane with HDKR (Hay-Davies-Klucher-Reindl).
  6. Annual plane-of-array total x performance ratio = specific yield (kWh/kWp).
"""
import json, math, os, sys

GSC = 1.367        # solar constant, kW/m2
ALBEDO = 0.20      # ground reflectance
PR_DEFAULT = 0.80  # performance ratio: soiling, temperature, inverter, wiring
MONTHS = ["JAN","FEB","MAR","APR","MAY","JUN","JUL","AUG","SEP","OCT","NOV","DEC"]
MONTH_AR = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]
DAYS = [31,28,31,30,31,30,31,31,30,31,30,31]
MIDDAY = [17,47,75,105,135,162,198,228,258,288,318,344]
LAT = {'alexandria':31.20,'cairo':30.04,'portsaid':31.26,'ismailia':30.60,'mansoura':31.04,
       'asyut':27.18,'minya':28.11,'sohag':26.56,'luxor':25.69,'aswan':24.09,'hurghada':27.26,
       'sharm':27.92,'matruh':31.35,'siwa':29.20,'kharga':25.44,'arish':31.13}

def declination(n):
    return 23.45*math.sin(math.radians(360.0*(284+n)/365.0))

def day_length(phi, dec):
    c = max(-1.0, min(1.0, -math.tan(math.radians(phi))*math.tan(math.radians(dec))))
    return 2*math.degrees(math.acos(c))/15.0

def h0_daily(phi, dec, n):
    ws = math.radians(day_length(phi,dec)*7.5)
    p, d = math.radians(phi), math.radians(dec)
    return max(1e-6,(24.0/math.pi)*GSC*(1+0.033*math.cos(math.radians(360.0*n/365.0)))*
               (math.cos(p)*math.cos(d)*math.sin(ws)+ws*math.sin(p)*math.sin(d)))

def erbs(kt):
    if kt <= 0.22: return min(1.0, 1-0.09*kt)
    if kt <= 0.80: return 0.9511-0.1604*kt+4.388*kt**2-16.638*kt**3+12.336*kt**4
    return 0.165

def cos_incidence(phi, dec, beta, gamma, omega_deg):
    p,d,b,g = (math.radians(x) for x in (phi,dec,beta,gamma))
    w = math.radians(omega_deg)
    c = (math.sin(d)*math.sin(p)*math.cos(b)
         - math.sin(d)*math.cos(p)*math.sin(b)*math.cos(g)
         + math.cos(d)*math.cos(p)*math.cos(b)*math.cos(w)
         + math.cos(d)*math.sin(p)*math.sin(b)*math.cos(g)*math.cos(w)
         + math.cos(d)*math.sin(b)*math.sin(g)*math.sin(w))
    return c

def poa_day(phi, ghi, dec, n, beta, gamma, step=1.0):
    """Daily plane-of-array irradiation (kWh/m2/day) on a fixed surface.
    gamma: surface azimuth in degrees from south, positive west."""
    ws = day_length(phi,dec)*7.5
    slices=[]; wsum=0.0; w=-ws
    while w <= ws:
        cz = math.cos(math.radians(0))  # placeholder
        cz = (math.sin(math.radians(phi))*math.sin(math.radians(dec))
              + math.cos(math.radians(phi))*math.cos(math.radians(dec))*math.cos(math.radians(w)))
        if cz > 0.0:
            slices.append((w,cz)); wsum += cz
        w += step
    if wsum <= 0: return 0.0
    kt = min(1.0, ghi/h0_daily(phi,dec,n))
    hd = ghi*erbs(kt); hb = ghi-hd
    h0 = h0_daily(phi,dec,n)
    ai = hb/h0                                   # anisotropy index
    f  = math.sqrt(max(0.0, hb/ghi)) if ghi>0 else 0.0
    b = math.radians(beta)
    total = 0.0
    for w,cz in slices:
        frac = cz/wsum
        gh = ghi*frac; bh = hb*frac; dh = hd*frac
        cti = cos_incidence(phi,dec,beta,gamma,w)
        if cti <= 0.0:
            total += dh*(1+math.cos(b))/2.0*(1-ai) + gh*ALBEDO*(1-math.cos(b))/2.0
            continue
        rb = min(cti/cz, 12.0)
        total += (bh+dh*ai)*rb + dh*(1-ai)*(1+math.cos(b))/2.0*(1+f*math.sin(b/2.0)**3) \
                 + gh*ALBEDO*(1-math.cos(b))/2.0
    return total

def annual(phi, ghi_month, beta=25.0, gamma=0.0, pr=PR_DEFAULT):
    poa_y=0.0; monthly=[]
    for i in range(12):
        d = poa_day(phi, ghi_month[i], declination(MIDDAY[i]), MIDDAY[i], beta, gamma)
        m = d*DAYS[i]; monthly.append(m); poa_y += m
    return poa_y, monthly

def best_tilt(phi, ghi_month, lo=0, hi=60):
    best=(None,-1.0)
    for t in range(lo,hi+1):
        y,_ = annual(phi, ghi_month, t, 0.0)
        if y > best[1]: best=(t,y)
    return best

def winter_noon_elevation(phi):
    """Sun elevation at solar noon on the December solstice: the lowest noon sun of the year."""
    return 90.0-abs(phi)-23.45

def summer_noon_elevation(phi):
    return 90.0-abs(phi-LAT.get('x',0))+23.45 if False else 90.0-abs(phi-23.45)

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cities.json')

def cities():
    return {c['id']: c for c in json.load(open(DATA))['cities']}

def report(c, kwp=1.0, tilt=None):
    phi, ghi = c['lat'], c['ghi']
    t = tilt if tilt is not None else best_tilt(phi, ghi)[0]
    poa, monthly = annual(phi, ghi, t, 0.0)
    spec = poa * PR_DEFAULT
    return dict(city=c['id'], lat=phi, tilt=t, poa=poa, specific=spec, kwh=spec * kwp,
                monthly=[m * PR_DEFAULT * kwp for m in monthly],
                noon_dec=winter_noon_elevation(phi))

def main(argv):
    args = {a.split('=',1)[0].lstrip('-'): a.split('=',1)[1] for a in argv[1:] if '=' in a}
    if 'lat' in args:
        lat = float(args['lat'])
        ghi = [float(x) for x in args['ghi'].split(',')] if 'ghi' in args else None
        if ghi is None:
            g = cities()['cairo']['ghi']
            ghi = g
            print('# no --ghi given: using Cairo monthly irradiation with your latitude', file=sys.stderr)
        t = int(args['tilt']) if 'tilt' in args else best_tilt(lat, ghi)[0]
        poa, monthly = annual(lat, ghi, t, 0.0)
        print('latitude %.2f  tilt %d  POA %.0f kWh/m2/yr  yield %.0f kWh/kWp/yr  December noon sun %.1f deg'
              % (lat, t, poa, poa * PR_DEFAULT, winter_noon_elevation(lat)))
        return 0
    print("%-11s %6s %8s %5s %8s %9s %8s" % ("city", "lat", "GHI/yr", "tilt", "POA/yr", "kWh/kWp", "noonDec"))
    for c in sorted(cities().values(), key=lambda c: c['id']):
        r = report(c)
        print("%-11s %6.2f %8.0f %5d %8.0f %9.0f %8.1f"
              % (r['city'], r['lat'], sum(c['ghi'][i] * DAYS[i] for i in range(12)),
                 r['tilt'], r['poa'], r['specific'], r['noon_dec']))
    return 0

if __name__ == '__main__':
    sys.exit(main(sys.argv))
