"""Ideal linear per-channel A32 model, factory service manual issue 1, drawing L937c2.

Run directly. Units SI. Input driven by 0-ohm noiseless source, output open beyond
factory R121. OP noise densities are scenarios. No loading from Z106 / following
stage, switch or supply noise, 1/f noise, parasitic C, THD or clipping model.
"""
import numpy as np


def analytical(f, pb=.5, pt=.5, rw=250.):
    s = 2j * np.pi * f
    r = 22000.
    bias = 1 / (2 / 2200 + s * 100e-6)
    src = (r+bias)/(2*r + bias + 1/(s*10e-6))
    z_b = 5400 + s*(2700**2*940e-9) + 1/(s*470e-9)
    z_t = 5600 + 1/(s*2.2e-9)
    arm_b = z_b + rw + 10000*pb*(1-pb)
    arm_t = z_t + rw + 10000*pt*(1-pt)
    common = src/(1 + r*((1-pb)/arm_b + (1-pt)/arm_t))
    tone = common*(1 + r/(1+s*r*22e-12)*(pb/arm_b+pt/arm_t))
    makeup = tone*(1 + r/(r+1/(s*10e-6)))
    output = makeup*r/(r+1/(s*10e-6))
    return src, common, common*z_b/arm_b, common*z_t/arm_t, makeup, output


def mna(f, pb=.5, pt=.5, en=18e-9, rw=250.):
    # Stamps for resistor admittance, thermal noise, capacitors and ideal op amps.
    # The pot tap is modelled as two resistance segments and a contact resistance.
    names = "vin cap bias n src p m eq tapb wb g mid gout tapt wt trec mneg mg make out".split()
    elems = len(names)
    size = elems + 5  # four op amps and voltage source for input
    names += ["z111a", "z111b", "z112a", "z112b", "drive"]
    eye = np.eye(size)
    mat = np.zeros((size,size), dtype=complex)
    sources = {}
    def node(label): return 0*eye[0] if not label else eye[names.index(label)]
    def adm(a, b, y):
        diff = node(a)-node(b)
        mat[:] += y*np.outer(diff, diff)
        return diff
    def resistor(name, a, b, r):
        noise = (4*1.380649e-23*298.15/r)**.5
        sources[name] = noise*adm(a,b,1/r)
    def cap(a,b,c): adm(a,b,2j*np.pi*f*c)
    def drive(name, plus, minus, out):
        row = node(name)
        mat[:] += np.outer(node(out),row) + np.outer(row,node(plus)-node(minus))
        if name != "drive":
            sources[name] = en*row
    drive("drive", "vin", "", "vin")
    resistor("r110", "bias", "", 2200)
    resistor("r111", "bias", "", 2200)
    cap("bias", "", 100e-6)
    cap("vin", "cap", 10e-6)
    resistor("r113", "cap", "n", 22000)
    resistor("r112", "n", "bias", 22000)
    drive("z111a", "n", "src", "src")
    resistor("r114", "src","p", 22000)
    resistor("r118", "eq","m", 22000)
    cap("eq", "m",22e-12)
    drive("z112a","p","m","eq")
    for tap, w, fraction in (("tapb","wb",pb), ("tapt","wt",pt)):
        resistor("low_"+w,"p",tap,10000*fraction)
        resistor("high_"+w,"m",tap,10000*(1-fraction))
        resistor("rw_"+w,tap,w,rw)
    cap("wb", "g",470e-9)
    resistor("r115","g","mid",2700)
    resistor("r116","mid","",2700)
    cap("gout","mid",940e-9)
    drive("z111b","g","gout","gout")
    cap("wt","trec",2.2e-9)
    resistor("r117","trec","",5600)
    drive("z112b","eq","mneg","make")
    resistor("r119","make","mneg",22000)
    resistor("r120","mneg","mg",22000)
    cap("mg","",10e-6)
    cap("make","out",10e-6)
    resistor("r121","out","",22000)
    z = np.linalg.solve(mat.T,node("out"))
    assert abs(z @ node("drive") - analytical(f,pb,pt,rw)[-1]) < 3e-9
    return {name:abs(z @ vec)**2 for name, vec in sources.items()}


if __name__ == "__main__":
    grid = np.geomspace(20, 20000, 501)
    print("Noise, 20Hz–20kHz, 25degC, µVrms, ideal middle taps, no A filter")
    for en in (18e-9,37e-9):
        res = [mna(f,en=en) for f in grid]
        var = {key:np.sum(np.diff(grid)*(v[:-1]+v[1:])/2)
               for key in res[0] for v in [np.array([row[key] for row in res])]}
        print("en:",en,"total:", np.sqrt(sum(var.values()))*1e6)
        print({key:round(np.sqrt(v)*1e6,3) for key,v in var.items()})
    print("AC: frequency, dB output and abs H/L, Wb, Wt per Vin, at Bass/Treb fractional settings.")
    for b,t in ((.5,.5),(31/63,31/63),(32/63,32/63),(0,.5),(1,.5),(.5,0),(.5,1),(1,1),(0,0)):
        print("pb,pt", b,t)
        for f in (20,80,89,1000,12000,20000):
            _,e,bw,tw,make,out = analytical(f,b,t)
            print(f, round(20*np.log10(abs(out)),3),*[round(abs(a),4) for a in (e,bw,tw)])
