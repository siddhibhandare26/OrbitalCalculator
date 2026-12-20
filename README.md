# Orbital Mechanics & Astrodynamics Solver

An interactive web-based orbital mechanics calculator built with **Python (Flask)**, **HTML5 Canvas**, and **JavaScript**.

## Features
- **Complete Solar System Dataset:** Official NASA/JPL gravitational parameters (μ), equatorial radii, and J₂ zonal harmonics for the Sun, Mercury, Venus, Earth, Moon, Mars, Jupiter, Saturn, Uranus, Neptune, and Pluto.
- **Keplerian Orbit Telemetry:** Semi-major axis, eccentricity, orbital period, periapsis/apoapsis velocities, escape velocity, specific mechanical energy (ε), and angular momentum (h).
- **J₂ Nodal Precession:** Computes daily orbital plane shift (Ω̇) for inclination and altitude design (e.g., Sun-Synchronous Orbits).
- **Hohmann Transfer & Propulsion:** Calculates Δv₁, Δv₂, total Δv, time of flight (TOF), and required propellant mass via the Tsiolkovsky rocket equation.
- **Live Visualizer & Export:** Real-time animated orbital path canvas and one-click CSV telemetry export.

## Project Structure
Orbital-Calculator/
├── app.py
├── requirements.txt
└── templates/
    └── index.html

## How to Run Locally
1. Install dependencies:
   pip install -r requirements.txt
2. Start the server:
   python app.py
3. Open http://127.0.0.1:5000 in your browser.
