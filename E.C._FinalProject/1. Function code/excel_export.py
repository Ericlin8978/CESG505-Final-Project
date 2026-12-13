"""Export the last applied engineering model and results to an Excel workbook."""
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter


def export_excel(filename, model, profile, results):
    wb = Workbook()
    summary = wb.active
    summary.title = 'Summary'
    load = model.building_load
    summary.append(['Parameter', 'Value', 'Unit'])
    for row in [('Building length', load.length if load else 0, 'm'),
                ('Building width', load.width if load else 0, 'm'),
                ('Building weight', load.weight if load else 0, 'kN'),
                ('Groundwater depth', model.gwt, 'm'),
                ('Primary consolidation', sum(r['settlement_m'] for r in results)*1000, 'mm'),
                ('Building height (visual only)', load.get_height() if load else 0, 'm'),
                ('Surface pressure', load.get_pressure() if load else 0, 'kPa'),
                ('Scope', 'OC/NC compression only; zero Cc and Cr excludes a layer', '')]:
        summary.append(row)
    layers = wb.create_sheet('Soil layers')
    keys = ('name', 'thickness', 'Gs', 'e0', 'Cc', 'Cr', 'delta_p')
    layers.append(['Layer ID', 'Name', 'Thickness (m)', 'Gs', 'e0', 'Cc', 'Cr', 'Delta p (kPa)', 'Dry unit weight (kN/m3)', 'Saturated unit weight (kN/m3)'])
    for i, layer in enumerate(model.layers, 1):
        p = layer.get_properties()
        layers.append([i, *[p[k] for k in keys], layer.gamma, layer.gamma_sat])
    stress = wb.create_sheet('Stress')
    stress.append(['Depth (m)', 'Initial total (kPa)', 'Initial effective (kPa)', 'Load increment (kPa)', 'Pore pressure (kPa)'])
    for row in zip(*(profile[k] for k in ('depth', 'total', 'effective', 'additional', 'pore'))):
        stress.append([float(x) for x in row])
    settlement = wb.create_sheet('Settlement')
    settlement.append(['Layer ID', 'Name', 'Top (m)', 'Bottom (m)', 'Mean load increment (kPa)', 'Cr settlement (mm)', 'Cc settlement (mm)', 'Primary consolidation (mm)'])
    details = wb.create_sheet('Sublayers')
    detail_keys = ('depth_m', 'thickness_m', 'sigma_i_kpa', 'sigma_p_kpa', 'sigma_f_kpa', 'delta_sigma_kpa', 'case', 'oc_mm', 'nc_mm')
    details.append(['Layer ID', 'Name', *detail_keys, 'total_mm'])
    for i, r in enumerate(results, 1):
        settlement.append([i, r['layer'], r['top'], r['bottom'], r['mean_delta_stress'], r['oc_m']*1000, r['nc_m']*1000, r['settlement_m']*1000])
        for s in r['sub_layers']:
            details.append([i, r['layer'], *[s[k] for k in detail_keys], s['oc_mm']+s['nc_mm']])
    for ws in wb:
        ws.freeze_panes = 'A2'
        ws.auto_filter.ref = ws.dimensions
        for cell in ws[1]:
            cell.font = Font(bold=True, color='FFFFFF')
            cell.fill = PatternFill('solid', fgColor='334E68')
        for col in ws.columns:
            width = max(len(str(cell.value or '')) for cell in col)
            ws.column_dimensions[get_column_letter(col[0].column)].width = min(65, max(12, width+2))
            for cell in col[1:]:
                if isinstance(cell.value, float):
                    cell.number_format = '0.0000'
                elif isinstance(cell.value, str):
                    cell.data_type = 's'  # User-entered names are text, not formulas.
    wb.save(filename)


def test():
    from site_model import SiteModel, sample_data
    from settlement_calculator import SettlementCalculator
    from tempfile import TemporaryDirectory
    from pathlib import Path
    m = SiteModel.from_data(sample_data())
    c = SettlementCalculator(m)
    total = c.calculate_total_settlement()
    profile, results = m.get_stress_profile(), c.get_results()
    with TemporaryDirectory() as d:
        path = Path(d) / 'test.xlsx'
        export_excel(path, m, profile, results)
        wb = load_workbook(path, data_only=True)
        assert len(wb.sheetnames) == 5
        assert abs(wb['Summary']['B6'].value - total*1000) < 1e-8
        assert wb['Sublayers'].max_row == 1 + sum(len(r['sub_layers']) for r in results)
        assert wb['Stress'].max_row == len(profile['depth'])+1
        wb.close()
    print('PASS excel_export: five sheets, settlement, stress and sublayer rows')


if __name__ == '__main__':
    test()
