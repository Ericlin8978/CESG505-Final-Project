"""Matplotlib drawing independent of Qt; same figure is displayed and exported."""
from pathlib import Path
from tempfile import TemporaryDirectory
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
from matplotlib.backends.backend_agg import FigureCanvasAgg
from site_model import SiteModel, sample_data
from settlement_calculator import SettlementCalculator


def draw_site(figure, model, profile, results):
    figure.clear()
    gs = figure.add_gridspec(2, 2, width_ratios=[.85, 1.25])
    ax_site = figure.add_subplot(gs[:, 0])
    ax_stress = figure.add_subplot(gs[0, 1])
    ax_settle = figure.add_subplot(gs[1, 1])
    h = model.get_total_depth()
    boundaries = model.get_layer_boundaries()
    colors = ['#D9BA83','#A99A88','#C7CFA5','#ADCAD6','#D8B7A0']
    for i, layer in enumerate(model.layers):
        top, bottom = boundaries[i:i+2]
        ax_site.add_patch(Rectangle((0,top),1,bottom-top, facecolor=colors[i%len(colors)], edgecolor='#555555'))
        ax_site.text(.5,(top+bottom)/2,f'{i+1}: {layer.name}',ha='center',va='center',fontsize=8,clip_on=True)
    ax_site.axhline(0,color='#333333',lw=1.5)
    if model.building_load:
        q = model.building_load.get_pressure()
        ax_site.add_patch(Rectangle((.17,-.09*h),.66,.09*h,facecolor='#667789'))
        ax_site.text(.5,-.045*h,f'q = {q:.1f} kPa',ha='center',va='center',fontsize=8,color='white')
    if model.gwt <= h:
        ax_site.axhline(model.gwt,color='#1677af',ls='--',lw=1.7,label=f'GWT = {model.gwt:g} m')
        ax_site.legend(loc='lower center',fontsize=8)
    else:
        ax_site.text(.5,.98,f'GWT below profile ({model.gwt:g} m)',transform=ax_site.transAxes,ha='center',va='top',fontsize=8)
    ax_site.set(xlim=(-.12,1.12),ylim=(h,-.14*h),ylabel='Depth below surface (m)',title='Soil profile')
    ax_site.set_xticks([])
    for key, label, color, style in [('total','Initial total','#333333','-'),('effective','Initial effective','#2563a6','-'),('additional','Load increment','#b64c3d','-'),('pore','Hydrostatic pore pressure','#238c94','--')]:
        ax_stress.plot(profile[key],profile['depth'],style,color=color,label=label,lw=1.6)
    ax_stress.set(xlabel='Vertical stress (kPa)',ylabel='Depth (m)',ylim=(h,0),title='Stress below load center')
    ax_stress.grid(alpha=.22); ax_stress.legend(fontsize=7,loc='best')
    labels = [f'{i+1}: {r["layer"]}' for i,r in enumerate(results)]
    values = [1000*r['settlement_m'] for r in results]
    oc=[1000*r['oc_m'] for r in results]; nc=[1000*r['nc_m'] for r in results]
    ax_settle.barh(range(len(values)),oc,label='Recompression (Cr)')
    ax_settle.barh(range(len(values)),nc,left=oc,label='Virgin compression (Cc)')
    ax_settle.legend(fontsize=7)
    ax_settle.set_yticks(range(len(values)),labels=labels,fontsize=8)
    ax_settle.invert_yaxis(); ax_settle.grid(axis='x',alpha=.2)
    ax_settle.set(xlabel='Settlement (mm)',title=f'Total settlement = {sum(values):.2f} mm')
    figure.subplots_adjust(left=.11,right=.97,bottom=.09,top=.91,wspace=.50,hspace=.50)
    return ax_site, ax_stress, ax_settle


def test():
    m=SiteModel.from_data(sample_data()); c=SettlementCalculator(m); c.calculate_total_settlement()
    f=Figure(figsize=(8,6)); canvas=FigureCanvasAgg(f)
    axes=draw_site(f,m,m.get_stress_profile(),c.get_results()); canvas.draw()
    assert len(axes)==3 and len(axes[1].lines)==4 and len(axes[2].patches)==6
    draw_site(f,m,m.get_stress_profile(),c.get_results()); assert len(f.axes)==3
    with TemporaryDirectory() as d:
        for ext,magic in [('png',b'\x89PNG'),('pdf',b'%PDF')]:
            p=Path(d)/('plot.'+ext); f.savefig(p); assert p.read_bytes().startswith(magic)
    print('PASS plot_data: axes, curves, layer bars, redraw, PNG and PDF signatures')


if __name__=='__main__':
    test()
