"""Reproduce the PDF examples. Run: python reproduce.py (requires NumPy)."""
import numpy as np
from arcam_l937 import mna
from models import arcam, arcam_position, db, f_arcam, fcenter, njw, njw_bass


def integrate(values, frequency):
    return np.sum((values[1:] + values[:-1]) * np.diff(frequency) / 2)


def a_weighting(f):
    square = f**2
    ratio = (12194**2 * square**2 / ((square + 20.6**2) *
             np.sqrt((square + 107.7**2) * (square + 737.9**2)) *
             (square + 12194**2)))
    return ratio * 10**(2/20)


freq = np.array([20., 50., 82., 100., 119., 200., 500.])
print("Frequency [Hz]", freq)
for boost in [3, 6]:
    print("Setting [dB]", boost)
    position = arcam_position(f_arcam, boost)
    print("A at idealized setting", position, db(arcam(freq, position)[0]).round(2))
    print("B1", db(njw_bass(freq, boost)).round(2))
    for c1, c2 in [(680., 160.), (470., 110.)]:
        print("B2", round(fcenter(c1, c2, 1000), 2), "Hz",
              db(njw(freq, c1, c2, boost, 1000)).round(2))

grid = np.geomspace(20., 20000., 501)
weight = a_weighting(grid)**2
for density in [18e-9, 37e-9]:
    spectrum = np.array([sum(mna(f, en=density).values()) for f in grid])
    print("A noise, unweighted / A-weighted [uV]",
          *(round(1e6 * np.sqrt(integrate(spectrum * w, grid)), 2) for w in [1, weight]))
kT4 = 4 * 1.380649e-23 * 298.15
external_density_sq = 4 * (kT4*1100 + (5e-9)**2) + 4*(5e-9)**2 + kT4*4400
external = 1e6 * np.sqrt(external_density_sq * integrate(weight, grid))
print("B external / B including chip (typ.) [uV(A)]", external, np.hypot(external, 6.4))
power_input = np.sqrt(65*8) / (34*33000/(33000+4700))
for boost in [0, 3, 6]:
    core = 10**(boost/20)
    pga = 2*core
    print("2 Vrms, boost [dB], NJW/PGA [Vrms], PGA margin / rated-power setting [dB]",
          boost, core, pga, db(27/(2*np.sqrt(2))/pga), db(power_input/pga))
