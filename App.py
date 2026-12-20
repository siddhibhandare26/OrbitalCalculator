import math
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Official NASA/JPL Planetary Fact Sheet & Astrodynamics Constants
# mu: Standard Gravitational Parameter (m^3/s^2)
# radius: Equatorial Radius (m)
# j2: Oblateness J2 zonal harmonic coefficient
# rot_period_hr: Sidereal rotation period (hours)
# color: Visual theme color for the orbit canvas
BODIES = {
    "Sun": {
        "mu": 1.32712440018e20, "radius": 695700000.0, "j2": 2.2e-7,
        "g": 274.0, "rot_hr": 609.12, "color": "#f59e0b", "type": "G-Type Main-Sequence Star"
    },
    "Mercury": {
        "mu": 2.2032e13, "radius": 2439700.0, "j2": 5.03e-5,
        "g": 3.7, "rot_hr": 1407.6, "color": "#9ca3af", "type": "Terrestrial Planet"
    },
    "Venus": {
        "mu": 3.24859e14, "radius": 6051800.0, "j2": 4.458e-6,
        "g": 8.87, "rot_hr": -5832.5, "color": "#eab308", "type": "Terrestrial Planet"
    },
    "Earth": {
        "mu": 3.986004418e14, "radius": 6378137.0, "j2": 1.08262668e-3,
        "g": 9.80665, "rot_hr": 23.9345, "color": "#3b82f6", "type": "Terrestrial Planet"
    },
    "Moon": {
        "mu": 4.9048695e12, "radius": 1737400.0, "j2": 2.027e-4,
        "g": 1.62, "rot_hr": 655.72, "color": "#cbd5e1", "type": "Natural Satellite (Earth)"
    },
    "Mars": {
        "mu": 4.282837e13, "radius": 3396190.0, "j2": 1.96045e-3,
        "g": 3.721, "rot_hr": 24.6229, "color": "#ef4444", "type": "Terrestrial Planet"
    },
    "Jupiter": {
        "mu": 1.26686534e17, "radius": 71492000.0, "j2": 1.4736e-2,
        "g": 24.79, "rot_hr": 9.925, "color": "#d97706", "type": "Gas Giant"
    },
    "Saturn": {
        "mu": 3.7931187e16, "radius": 60268000.0, "j2": 1.6298e-2,
        "g": 10.44, "rot_hr": 10.656, "color": "#fde047", "type": "Gas Giant"
    },
    "Uranus": {
        "mu": 5.793939e15, "radius": 25559000.0, "j2": 3.34343e-3,
        "g": 8.69, "rot_hr": -17.24, "color": "#38bdf8", "type": "Ice Giant"
    },
    "Neptune": {
        "mu": 6.836529e15, "radius": 24764000.0, "j2": 3.411e-3,
        "g": 11.15, "rot_hr": 16.11, "color": "#6366f1", "type": "Ice Giant"
    },
    "Pluto": {
        "mu": 8.71e11, "radius": 1188300.0, "j2": 0.0,
        "g": 0.62, "rot_hr": -153.29, "color": "#a8a29e", "type": "Dwarf Planet (Kuiper Belt)"
    }
}

G0 = 9.80665  # Standard Earth gravity for Isp equation (m/s^2)

@app.route("/")
def home():
    return render_template("index.html", bodies=list(BODIES.keys()))

@app.route("/calculate", methods=["POST"])
def calculate():
    data = request.json
    body_name = data.get("body", "Earth")
    alt_p_km = max(0.0, float(data.get("perigee", 400)))
    alt_a_km = max(0.0, float(data.get("apogee", 400)))
    target_alt_km = max(0.0, float(data.get("target_alt", 35786)))
    inclination_deg = float(data.get("inclination", 51.6))
    isp_sec = max(1.0, float(data.get("isp", 320)))
    dry_mass_kg = max(1.0, float(data.get("dry_mass", 1000)))

    body = BODIES[body_name]
    mu = body["mu"]
    R = body["radius"]
    j2 = body["j2"]

    hp = min(alt_p_km, alt_a_km) * 1000.0
    ha = max(alt_p_km, alt_a_km) * 1000.0

    rp = R + hp
    ra = R + ha
    a = (rp + ra) / 2.0
    eccentricity = (ra - rp) / (ra + rp)

    # Vis-Viva Velocities & Escape Velocity
    v_perigee = math.sqrt(mu * (2.0 / rp - 1.0 / a))
    v_apogee = math.sqrt(mu * (2.0 / ra - 1.0 / a))
    v_escape_p = math.sqrt(2.0 * mu / rp)

    # Orbital Period (Kepler's 3rd Law) & Mean Motion
    period_sec = 2.0 * math.pi * math.sqrt((a ** 3) / mu)
    n_rad_s = 2.0 * math.pi / period_sec

    # Specific Angular Momentum & Specific Mechanical Energy
    h_spec = rp * v_perigee / 1e6  # km^2/s
    energy_mj_kg = (-mu / (2.0 * a)) / 1e6

    # J2 Nodal Precession Rate (deg/day)
    inc_rad = math.radians(inclination_deg)
    p_param = a * (1.0 - eccentricity ** 2)
    domega_rad_s = -1.5 * n_rad_s * j2 * ((R / p_param) ** 2) * math.cos(inc_rad)
    nodal_prec_deg_day = math.degrees(domega_rad_s) * 86400.0

    # Hohmann Transfer (from circular parking orbit at perigee to circular target orbit)
    r1 = rp
    r2 = R + (target_alt_km * 1000.0)
    v_circ_1 = math.sqrt(mu / r1)
    v_circ_2 = math.sqrt(mu / r2)
    a_trans = (r1 + r2) / 2.0
    v_trans_1 = math.sqrt(mu * (2.0 / r1 - 1.0 / a_trans))
    v_trans_2 = math.sqrt(mu * (2.0 / r2 - 1.0 / a_trans))

    dv1 = abs(v_trans_1 - v_circ_1)
    dv2 = abs(v_circ_2 - v_trans_2)
    total_dv = dv1 + dv2
    tof_hr = (math.pi * math.sqrt((a_trans ** 3) / mu)) / 3600.0

    # Tsiolkovsky Rocket Equation: m0 = mf * exp(dv / (Isp * g0))
    mass_ratio = math.exp(total_dv / (isp_sec * G0))
    wet_mass_kg = dry_mass_kg * mass_ratio
    propellant_kg = wet_mass_kg - dry_mass_kg

    return jsonify({
        "body": body_name,
        "body_type": body["type"],
        "body_color": body["color"],
        "body_mu_sci": f"{mu:.4e}",
        "body_radius_km": round(R / 1000.0, 1),
        "body_g": body["g"],
        "semi_major_km": round(a / 1000.0, 2),
        "eccentricity": round(eccentricity, 5),
        "v_perigee_kms": round(v_perigee / 1000.0, 3),
        "v_apogee_kms": round(v_apogee / 1000.0, 3),
        "v_escape_kms": round(v_escape_p / 1000.0, 3),
        "period_min": round(period_sec / 60.0, 2),
        "period_hr": round(period_sec / 3600.0, 2),
        "h_spec": round(h_spec, 1),
        "energy_mj_kg": round(energy_mj_kg, 3),
        "nodal_prec_deg_day": round(nodal_prec_deg_day, 4),
        "dv1_ms": round(dv1, 1),
        "dv2_ms": round(dv2, 1),
        "total_dv_ms": round(total_dv, 1),
        "tof_hr": round(tof_hr, 2),
        "propellant_kg": round(propellant_kg, 1),
        "wet_mass_kg": round(wet_mass_kg, 1),
        "mass_ratio": round(mass_ratio, 3)
    })

if __name__ == "__main__":
    app.run(debug=True)