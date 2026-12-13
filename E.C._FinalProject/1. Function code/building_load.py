"""Uniform rectangular surface load (add different shape in the future maybe...)."""
from math import atan2, hypot, isfinite, pi, isclose


class BuildingLoad:
    def __init__(self, length, width, weight):
        self.set_properties(length, width, weight)

    def set_properties(self, length, width, weight):
        l, b, w = map(float, (length, width, weight))
        if not all(isfinite(v) for v in (l, b, w)) or l <= 0 or b <= 0 or w < 0:
            raise ValueError('Building length/width must be positive; weight must be nonnegative.')
        if not isfinite(l*b) or l*b == 0 or not isfinite(w/(l*b)):
            raise ValueError('Building area or pressure is outside the numeric range.')
        self.length, self.width, self.weight = l, b, w

    def get_area(self):
        return self.length * self.width

    def get_height(self):
        return (self.length + self.width) / 2

    def get_pressure(self):
        return self.weight / self.get_area()

    def get_additional_stress(self, z):
        z = float(z)
        if not isfinite(z) or z < 0:
            raise ValueError('Depth must be finite and nonnegative.')
        q = self.get_pressure()
        if z == 0:
            return q
        # Four equal corner rectangles, scaled to avoid large intermediate products.
        a, b = self.length/2, self.width/2
        scale = max(a, b, z)
        a, b, d = a/scale, b/scale, z/scale
        r = hypot(a, b, d)
        angle = atan2(a*b, d*r)
        term = (a*b*d/r)*(1/(a*a+d*d)+1/(b*b+d*d))
        return q * (2/pi) * (angle + term)

    def get_properties(self):
        return dict(length=self.length, width=self.width, weight=self.weight)


def test():
    import numpy as np
    load = BuildingLoad(10, 8, 8000)
    assert load.get_area() == 80 and load.get_pressure() == 100
    assert load.get_additional_stress(0) == 100
    # Independent Gauss-Legendre integration of Boussinesq point-load kernel.
    x, w = np.polynomial.legendre.leggauss(100)
    X, Y = np.meshgrid(5*x, 4*x)
    for z in (1, 2, 5, 10, 30):
        integral = 100*20*np.sum(np.outer(w,w)*3*z**3/(2*pi*(X**2+Y**2+z*z)**2.5))
        assert isclose(load.get_additional_stress(z), integral, rel_tol=1e-9)
    assert load.get_additional_stress(20) < load.get_additional_stress(2)
    assert BuildingLoad(8,10,8000).get_additional_stress(5) == load.get_additional_stress(5)
    assert BuildingLoad(10,8,0).get_additional_stress(5) == 0

    # Test building height
    assert isclose(load.get_height(), 9.0)

    # Test height with different dimensions
    assert isclose(
        BuildingLoad(20, 10, 8000).get_height(), 15.0
    )

    print(
        'PASS building_load: area, pressure, surface, independent numerical integration (5 depths), symmetry, zero load, height')


if __name__ == '__main__':
    test()
