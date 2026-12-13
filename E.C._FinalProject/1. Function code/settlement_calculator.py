"""Use site model to calculate the settlement, total stress, effective stress, and pore pressure for each layer."""
from math import isclose, log10
import numpy as np
from site_model import SiteModel, sample_data

class SettlementCalculator:
    def __init__(self, site_model):
        self.site_model=site_model
        self.results=[]

    def calculate_layer_settlement(self,index,subdivisions=100):
        if not isinstance(subdivisions,int) or subdivisions<1:
            raise ValueError('Subdivisions must be a positive integer.')
        layer=self.site_model.layers[index]
        top,bottom=self.site_model.get_layer_boundaries()[index:index+2]
        dz=(bottom-top)/subdivisions
        midpoints=top+(np.arange(subdivisions)+.5)*dz
        rows=[]
        for z in midpoints:
            si=self.site_model.get_effective_stress(z)
            ds=self.site_model.get_additional_stress(z)
            sp=si+layer.params['delta_p']; sf=si+ds
            oc,nc=layer.material.strain_components(si,ds)
            rows.append(dict(depth_m=float(z),thickness_m=float(dz),sigma_i_kpa=si,
                             sigma_p_kpa=sp,sigma_f_kpa=sf,delta_sigma_kpa=ds,
                             case='Cr only' if sf<=sp else 'Cr + Cc',
                             oc_mm=float(oc*dz*1000),nc_mm=float(nc*dz*1000)))
        oc=sum(r['oc_mm'] for r in rows)/1000; nc=sum(r['nc_mm'] for r in rows)/1000
        return dict(layer=layer.name,top=float(top),bottom=float(bottom),
                    mean_delta_stress=float(np.mean([r['delta_sigma_kpa'] for r in rows])),
                    settlement_m=oc+nc,oc_m=oc,nc_m=nc,sub_layers=rows)

    def calculate_total_settlement(self,subdivisions=100):
        self.results=[self.calculate_layer_settlement(i,subdivisions) for i in range(len(self.site_model.layers))]
        return sum(r['settlement_m'] for r in self.results)

    def get_results(self):
        from copy import deepcopy
        return deepcopy(self.results)

def test():
    m=SiteModel.from_data(sample_data()); c=SettlementCalculator(m)
    s=c.calculate_total_settlement(100)
    assert s>0 and isclose(s,c.calculate_total_settlement(200),rel_tol=.01)
    m.building_load.weight=0; assert c.calculate_total_settlement()==0
    # Homework 2 regression: convert original inputs exactly to SI, use uniform fill only for benchmark.
    # 62.4 pcf converted to SI differs slightly from the application's standard 9.81.
    # Temporarily use the notebook's exact converted water weight and restore class constants.
    from soil_layer import SoilLayer
    water=62.4*0.157087463846
    old_s,old_m=SoilLayer.GAMMA_W,SiteModel.GAMMA_W
    try:
        SoilLayer.GAMMA_W=SiteModel.GAMMA_W=water
        base=dict(Gs=2.7,e0=1.54,delta_p=200*0.04788025898)
        m=SiteModel([SoilLayer('Dry overburden',3*.3048,Cc=0,Cr=0,**base),
                     SoilLayer('Clay',25*.3048,Cc=.75,Cr=.05,**base)],gwt=3*.3048)
        m.get_additional_stress=lambda z:130*5*0.04788025898
        c=SettlementCalculator(m); total=c.calculate_total_settlement(7)*1000
        assert isclose(total,17.3303*25.4,abs_tol=.002)
        assert len(c.results[1]['sub_layers'])==7
        assert isclose(c.results[1]['oc_m']+c.results[1]['nc_m'],total/1000)
        print(f'PASS test: {total:.4f} mm (7 clay sublayers)')
    finally:
        SoilLayer.GAMMA_W,SiteModel.GAMMA_W=old_s,old_m
    print('PASS settlement_calculator: zero load, refinement, original Homework 2 regression')

def test_sand_settlement():

    data = sample_data()

    # Exclude settlement of the first
    # and third soil layers
    for i in (0, 2):
        data['layers'][i]['Cc'] = 0.0
        data['layers'][i]['Cr'] = 0.0
        data['layers'][i]['delta_p'] = 0.0

    model = SiteModel.from_data(data)

    calculator = SettlementCalculator(model)

    total = calculator.calculate_total_settlement()

    results = calculator.get_results()

    # Sand settlement
    assert results[0]['settlement_m'] == 0.0

    # Clay settlement
    assert results[1]['settlement_m'] > 0.0

    # Dense sand settlement
    assert results[2]['settlement_m'] == 0.0

    # Total settlement equals clay settlement
    assert isclose(
        total,
        results[1]['settlement_m']
    )

    print("PASS sand settlement exclusion")

if __name__=='__main__':
    test()
    test_sand_settlement()
