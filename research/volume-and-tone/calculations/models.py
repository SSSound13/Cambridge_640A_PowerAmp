import numpy as np

def db(x):
    return 20*np.log10(abs(x))

def arcam(f,position,scale=1.0,rw=250.0):
    """Arcam L937C2. Core between Z111A and Z112B, treble in center."""
    s=2j*np.pi*np.asarray(f)
    z_bass=5400+s*2700**2*940e-9*scale+1/(s*470e-9*scale)
    z_high=5600+1/(s*2.2e-9)
    feedback=22000/(1+s*22000*22e-12)
    mass=[(position,z_bass),(.5,z_high)]
    top=0
    bottom=0
    for t,z in mass:
        admittance=1/(z+10000*t*(1-t)+rw)
        top+=(1-t)*admittance
        bottom+=t*admittance
    end=1/(1+22000*top)
    h=end*(1+feedback*bottom)
    return h,end

def njw(f,c1,c2,code,r3=4700):
    """Manufacturer's MIDDLE boost example p.13. Returns the complex response."""
    rsum=34633
    r2={3:22907,6:14605}[code]
    c1,c2=c1*1e-9,c2*1e-9
    t2=rsum*r3*c1*c2
    a=r2*c2+r3*(c1+c2)
    b=rsum*c2+r3*(c1+c2)
    s=2j*np.pi*np.asarray(f)
    return (1+s*b+s*s*t2)/(1+s*a+s*s*t2)

def njw_bass(f,code):
    """Stock Nisshinbo BASS network. Complex boost from page 12."""
    r1,r2={3:(10450,19350),6:(18150,11650)}[code]
    r,c=3900,100e-9
    s=2j*np.pi*np.asarray(f)
    r=r+1/(s*10e-6)  # series return capacitor in the application circuit, p. 11
    return (r+r1+r2+s*c*r*(r1+r2))/(r+r2+s*c*r*(r1+r2))

def arcam_position(f0,peak):
    lo,hi=.5,1.
    for _ in range(50):
        middle=(lo+hi)/2
        if db(arcam(f0,middle)[0]) < peak:lo=middle
        else:hi=middle
    return (lo+hi)/2

def fcenter(c1,c2,r3=4700):
    return 1/(2*np.pi*np.sqrt(34633*r3*c1*c2*1e-18))

f_arcam=1/(2*np.pi*np.sqrt(2700**2*940e-9*470e-9))
if __name__=='__main__':
    freq=[20,40,50,80,100,120,200,500,1000]
    print('Arcam nominal resonator',f_arcam)
    for code in (3,6):
        pos=arcam_position(f_arcam,code)
        print('Arcam',code,pos, db(arcam(freq,pos)[0]).round(2))
        print('NJW BASS',code, db(njw_bass(freq,code)).round(2))
        print('NJW MIDDLE',code, db(njw(freq,56,390,code)).round(2))
