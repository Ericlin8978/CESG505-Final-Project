"""Soil layer with phase-relation inputs from CESG 561 Homework 2 (SI)."""
from math import isfinite, isclose
from material_model import ConsolidationMaterial

class SoilLayer:
    GAMMA_W = 9.81
    def __init__(self, name, thickness, Gs, e0, Cc, Cr, delta_p):
        self.set_properties(name, thickness, Gs, e0, Cc, Cr, delta_p)

    def set_properties(self, name, thickness, Gs, e0, Cc, Cr, delta_p):
        name = str(name).strip()
        h, gs = float(thickness), float(Gs)
        if not name or not isfinite(h) or h <= 0 or not isfinite(gs) or gs <= 1:
            raise ValueError('Require layer name, positive thickness and Gs > 1.')
        material = ConsolidationMaterial(dict(e0=e0,Cc=Cc,Cr=Cr,delta_p=delta_p))
        self.name, self.thickness, self.Gs = name, h, gs
        self.material = material
        self.params = material.get_parameters()
        e = self.params['e0']
        self.gamma = gs*self.GAMMA_W/(1+e)
        self.gamma_sat = self.GAMMA_W*(gs+e)/(1+e)

    def get_properties(self):
        return dict(name=self.name,thickness=self.thickness,Gs=self.Gs,**self.params)

    def get_thickness(self):
        return self.thickness

    def get_unit_weights(self):
        return dict(gamma_d=self.gamma,gamma_sat=self.gamma_sat,gamma_b=self.gamma_sat-self.GAMMA_W)

def test():
    s=SoilLayer('Clay',2,2.7,1.54,.75,.05,10)
    assert s.get_thickness()==2 and isclose(s.gamma,2.7*9.81/2.54)
    assert isclose(s.gamma_sat,9.81*4.24/2.54)
    assert isclose(s.get_unit_weights()['gamma_b'],9.81*1.7/2.54)
    try: s.set_properties('Bad',-1,2.7,1.54,.75,.05,10)
    except ValueError: assert s.name=='Clay'
    else: raise AssertionError('Negative thickness accepted')
    print('PASS soil_layer: phase relations, properties, atomic validation')

if __name__=='__main__': test()
