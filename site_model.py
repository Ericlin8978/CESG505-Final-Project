"""Combine the soil layer model, and calculate the soil stress(total stress, effective stress, and pore pressure."""
from math import isfinite, isclose
import numpy as np
from soil_layer import SoilLayer
from building_load import BuildingLoad


class SiteModel:
    GAMMA_W = 9.81

    def __init__(self, layers=None, gwt=2.0, building_load=None):
        self.layers = []
        self.set_gwt(gwt)
        self.building_load = building_load
        for layer in layers or []:
            self.add_layer(layer)

    @classmethod
    def from_data(cls, data):
        return cls([SoilLayer(**p) for p in data['layers']], data['gwt'],
                   BuildingLoad(**data['building']))

    def add_layer(self, layer):
        if not isinstance(layer, SoilLayer):
            raise TypeError('Expected SoilLayer')
        self.layers.append(layer)

    def remove_layer(self, index):
        if not 0 <= index < len(self.layers):
            raise IndexError('Layer index out of range')
        return self.layers.pop(index)

    def move_layer(self, old_index, new_index):

        n = len(self.layers)

        if not 0 <= old_index < n:
            raise IndexError("Old layer index out of range")

        if not 0 <= new_index < n:
            raise IndexError("New layer index out of range")

        layer = self.layers.pop(old_index)

        self.layers.insert(new_index, layer)

    def get_layers(self):
        return self.layers.copy()

    def set_gwt(self, depth):
        d = float(depth)
        if not isfinite(d) or d < 0:
            raise ValueError('Groundwater depth must be finite and >= 0 m.')
        self.gwt = d

    def get_total_depth(self):
        return sum(l.thickness for l in self.layers)

    def get_layer_boundaries(self):
        return np.r_[0., np.cumsum([l.thickness for l in self.layers])]

    def _check_depth(self, z):
        z = float(z)
        if not isfinite(z) or not 0 <= z <= self.get_total_depth():
            raise ValueError('Depth must lie within the modeled soil stack.')
        return z

    def get_total_stress(self, z):
        z = self._check_depth(z)
        total = 0.
        for layer, top, bottom in zip(self.layers, self.get_layer_boundaries()[:-1], self.get_layer_boundaries()[1:]):
            end = min(bottom, z)
            if end <= top:
                break
            dry = max(0., min(end, self.gwt)-top)
            wet = end-top-dry
            total += dry*layer.gamma + wet*layer.gamma_sat
        return total

    def get_pore_pressure(self, z):
        return self.GAMMA_W*max(0., self._check_depth(z)-self.gwt)

    def get_effective_stress(self, z):
        return self.get_total_stress(z)-self.get_pore_pressure(z)

    def get_additional_stress(self, z):
        z = self._check_depth(z)
        return self.building_load.get_additional_stress(z) if self.building_load else 0.

    def get_stress_profile(self, points=201):
        h = self.get_total_depth()
        if h <= 0:
            raise ValueError('Add at least one soil layer before calculating.')
        z = np.unique(np.r_[np.linspace(0,h,points), self.get_layer_boundaries(),
                            min(self.gwt,h)])
        return {'depth':z, 'total':np.array([self.get_total_stress(d) for d in z]),
                'pore':np.array([self.get_pore_pressure(d) for d in z]),
                'effective':np.array([self.get_effective_stress(d) for d in z]),
                'additional':np.array([self.get_additional_stress(d) for d in z])}


def sample_data():
    return {'gwt':2.,'building':{'length':10.,'width':8.,'weight':8000.},
            'layers':[dict(name='Sand',thickness=3.,Gs=2.65,e0=.65,Cc=.06,Cr=.01,delta_p=15.),
                      dict(name='Clay',thickness=4.,Gs=2.7,e0=1.54,Cc=.75,Cr=.05,delta_p=9.57605),
                      dict(name='Dense sand',thickness=3.,Gs=2.65,e0=.45,Cc=.03,Cr=.005,delta_p=40.)]}


def test():
    m=SiteModel.from_data(sample_data())
    assert m.get_total_depth()==10
    # Independent phase-relation and overburden hand calculation.
    g1=2.65*9.81/1.65; gs1=9.81*(2.65+.65)/1.65
    gs2=9.81*(2.7+1.54)/2.54
    assert isclose(m.get_total_stress(3),2*g1+gs1)
    assert isclose(m.get_effective_stress(7),2*g1+gs1+4*gs2-5*9.81)
    m.set_gwt(0); assert isclose(m.get_total_stress(3),3*gs1)
    m.set_gwt(20); assert m.get_pore_pressure(10)==0 and isclose(m.get_total_stress(3),3*g1)
    m.remove_layer(1); assert m.get_total_depth()==6
    m.add_layer(SoilLayer('New',1,2.65,.6,.1,.02,10)); assert m.get_total_depth()==7
    p=m.get_stress_profile(); assert np.allclose(p['total']-p['pore'],p['effective'])
    m.set_gwt(2); assert 2 in m.get_stress_profile()['depth']
    try:
        m.set_gwt(-1)
    except ValueError:
        assert m.gwt==2
    else:
        raise AssertionError('Negative groundwater depth accepted')
    try:
        SiteModel().get_stress_profile()
    except ValueError:
        pass
    else:
        raise AssertionError('Empty stack accepted')
    print('PASS site_model: hand calculations, water table inside/above/below stack, add/remove, stress identity')
def test_move_layer():

    layer1 = SoilLayer(
        "Sand", 3, 2.65, 0.65, 0.06, 0.01, 15
    )

    layer2 = SoilLayer(
        "Clay", 4, 2.7, 1.54, 0.75, 0.05, 10
    )

    layer3 = SoilLayer(
        "Dense Sand", 3, 2.65, 0.45, 0.03, 0.005, 40
    )

    layer4 = SoilLayer(
        "Soft Clay", 2, 2.7, 1.8, 0.8, 0.08, 10
    )

    site = SiteModel(
        layers=[layer1, layer2, layer3, layer4],
        gwt=2.0
    )

    # Test 1: Move upward
    site.move_layer(3, 1)

    assert site.layers == [
        layer1, layer4, layer2, layer3
    ]

    # Test 2: Move downward
    site.move_layer(1, 3)

    assert site.layers == [
        layer1, layer2, layer3, layer4
    ]

    # Test 3: Move to the same position
    site.move_layer(1, 1)

    assert site.layers == [
        layer1, layer2, layer3, layer4
    ]

    # Test 4: Number of layers
    assert len(site.layers) == 4

    # Test 5: Total thickness
    assert sum(l.thickness for l in site.layers) == 12

    # Test 6: Groundwater table
    assert site.gwt == 2.0

    # Test 7: Invalid indices
    before = site.layers.copy()

    for old, new in [(-1, 0), (0, -1), (4, 0), (0, 4)]:

        try:
            site.move_layer(old, new)

        except IndexError:
            assert site.layers == before

        else:
            raise AssertionError("Invalid index accepted")

    print("PASS move_layer")

if __name__ == '__main__':
    test()
    test_move_layer()
