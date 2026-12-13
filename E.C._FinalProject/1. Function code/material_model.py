"""Define the method to calculate the NC or OC strain, so this will use the parameters of soil layer"""
from math import isfinite, isclose
#this import is for test
from soil_layer import *

class MaterialModel:
    def __init__(self, params):
        self.set_parameters(params)

    def set_parameters(self, params):
        raise NotImplementedError

    def get_parameters(self):
        return self.params.copy()

    def get_strain(self, delta_sigma, sigma_i):
        raise NotImplementedError


class ConsolidationMaterial(MaterialModel):
    def set_parameters(self, params):
        cc, cr, e0, dp = (float(params[k]) for k in ('Cc','Cr','e0','delta_p'))
        if not all(isfinite(x) and x >= 0 for x in (cc,cr,e0,dp)) or cr > cc:
            raise ValueError('Require Cc >= Cr >= 0, e0 >= 0 and delta_p >= 0.')
        self.params = dict(Cc=cc,Cr=cr,e0=e0,delta_p=dp)

    def strain_components(self, sigma_i, delta_sigma):
        from math import log10
        si, ds = float(sigma_i), float(delta_sigma)
        if not isfinite(si) or si <= 0 or not isfinite(ds) or ds < 0:
            raise ValueError('Consolidation requires positive initial effective stress and nonnegative load.')
        p = self.params
        sp, sf = si+p['delta_p'], si+ds
        oc = p['Cr']/(1+p['e0'])*log10(min(sf,sp)/si)
        nc = p['Cc']/(1+p['e0'])*log10(sf/sp) if sf > sp else 0.
        return oc,nc

    def get_strain(self, delta_sigma, sigma_i):
        return sum(self.strain_components(sigma_i,delta_sigma))


def test_consolidation():
    from math import log10
    m=ConsolidationMaterial(dict(Cc=.75,Cr=.05,e0=1.54,delta_p=200))
    oc,nc=m.strain_components(400,100)
    assert isclose(oc,.05/2.54*log10(500/400)) and nc==0
    oc,nc=m.strain_components(400,650)
    assert isclose(oc,.05/2.54*log10(600/400))
    assert isclose(nc,.75/2.54*log10(1050/600))
    assert m.get_strain(0,400)==0
    assert m.strain_components(400,200)[1]==0
    print('PASS consolidation material: Cr only, Cr + Cc, threshold, zero load')
    s1 = SoilLayer("Sand", 3, 2.65, 0.65, 0.06, 0.01, 15)

    s2 = SoilLayer("Clay", 4, 2.70, 1.54, 0.75, 0.05, 9.576)

    print(s1.material.get_parameters())
    print(s2.material.get_parameters())

if __name__ == '__main__':
    test_consolidation()
