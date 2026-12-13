"""Matplotlib drawing independent of Qt; same figure is displayed and exported."""
from pathlib import Path
from tempfile import TemporaryDirectory
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle, Patch
from matplotlib.backends.backend_agg import FigureCanvasAgg
from site_model import SiteModel, sample_data
from settlement_calculator import SettlementCalculator


def draw_site_2d(ax_site, model, colors):
    h = model.get_total_depth()
    boundaries = model.get_layer_boundaries()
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


def draw_site_3d(ax, model, colors):
    """Visual geometry only; no change to the stress/settlement model."""
    h = model.get_total_depth()
    load = model.building_load
    L, B = (load.length, load.width) if load else (max(h, 1), max(h, 1))
    H = load.get_height() if load else 0.0
    # Horizontal display domain: twice the loaded dimensions.
    boundaries = model.get_layer_boundaries()
    handles = []
    for i, layer in enumerate(model.layers):
        top, bottom = boundaries[i:i + 2]

        color = colors[i % len(colors)]

        ax.bar3d(
            -L, -B, -bottom,
            2 * L, 2 * B, bottom - top,
            color=color,
            edgecolor='#555555',
            linewidth=.4,
            shade=True,
            zorder=len(model.layers) - i
        )

        handles.append(
            Patch(
                facecolor=color,
                label=f'{i + 1}: {layer.name}'
            )
        )
    if load:
        ax.bar3d(-L/2, -B/2, 0, L, B, H, color='#667789',
                 edgecolor='#333333', linewidth=.5, shade=True, zorder=len(model.layers)+2)
        ax.text(0, 0, H, f'q = {load.get_pressure():.1f} kPa', ha='center', fontsize=8, zorder=len(model.layers)+3)
    if model.gwt <= h:
        # Draw the water table on the outside faces so it remains visible
        # even when soil blocks are opaque.
        z = -model.gwt
        ax.plot(
            [-L, L, L],
            [-B, -B, B],
            [z] * 3,
            color='#1677af',
            linestyle='--',
            linewidth=2,
            zorder=len(model.layers) + 1
        )
        ax.text(
            L, -B, z,
            f'GWT {model.gwt:g} m',
            color='#1677af',
            fontsize=8,
            zorder=len(model.layers) + 3
        )
    else:
        ax.text2D(.02,.97,f'GWT below profile ({model.gwt:g} m)', transform=ax.transAxes, fontsize=8)
    ax.set(xlim=(-L,L), ylim=(-B,B), zlim=(-max(h,.01),max(H,.01)),
           xlabel='X (m)', ylabel='Y (m)', zlabel='Elevation (m)', title='3D site profile')
    ax.set_box_aspect((2*L,2*B,max(h+H,.01)))
    ax.view_init(elev=30, azim=-60)
    if handles:
        ax.legend(handles=handles, fontsize=7, loc='upper left')


def draw_site(figure, model, profile, results, view_mode="2D"):
    if view_mode not in ("2D", "3D"):
        raise ValueError("view_mode must be 2D or 3D")
    figure.clear()
    gs = figure.add_gridspec(2, 2, width_ratios=[.85, 1.25])
    if view_mode == "3D":

        ax_site = figure.add_subplot(
            gs[:, 0],
            projection="3d",
            computed_zorder=False
        )

    else:

        ax_site = figure.add_subplot(gs[:, 0])
    ax_stress = figure.add_subplot(gs[0, 1])
    ax_settle = figure.add_subplot(gs[1, 1])
    h = model.get_total_depth()
    colors = ['#D9BA83','#A99A88','#C7CFA5','#ADCAD6','#D8B7A0']
    if view_mode == '3D':
        draw_site_3d(ax_site, model, colors)
    else:
        draw_site_2d(ax_site, model, colors)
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
    ax_settle.set(xlabel='Settlement (mm)',title=f'Primary consolidation = {sum(values):.2f} mm')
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


def test_3d():
    m = SiteModel.from_data(sample_data())
    c = SettlementCalculator(m)
    c.calculate_total_settlement()
    f = Figure(figsize=(10, 7)); canvas = FigureCanvasAgg(f)
    for mode in ('3D', '2D', '3D'):
        axes = draw_site(f, m, m.get_stress_profile(), c.get_results(), mode)
        canvas.draw()
        assert len(f.axes) == 3
        assert axes[0].name == ('3d' if mode == '3D' else 'rectilinear')
        assert len(axes[1].lines) == 4 and len(axes[2].patches) == 6
        if mode == '3D':
            assert len(axes[0].collections) == len(m.layers) + 1
    with TemporaryDirectory() as d:
        for ext, magic in [('png', b'\x89PNG'), ('pdf', b'%PDF')]:
            p = Path(d)/('plot3d.'+ext)
            f.savefig(p)
            assert p.read_bytes().startswith(magic)
    print('PASS plot_data 3D: geometry, mode switching, curves, bars, export')

def preview():

    # Create the sample site model
    model = SiteModel.from_data(sample_data())

    # Calculate settlement
    calculator = SettlementCalculator(model)
    calculator.calculate_total_settlement()

    # Get stress and settlement results
    profile = model.get_stress_profile()
    results = calculator.get_results()

    # Create output folder
    output_dir = Path(__file__).resolve().parent / "preview"
    output_dir.mkdir(exist_ok=True)

    # Generate both 2D and 3D figures
    for mode in ("2D", "3D"):

        figure = Figure(figsize=(12, 8))

        canvas = FigureCanvasAgg(figure)

        draw_site(
            figure,
            model,
            profile,
            results,
            view_mode=mode
        )

        canvas.draw()

        output_path = output_dir / f"site_model_{mode}.png"

        figure.savefig(
            output_path,
            dpi=200,
            bbox_inches="tight"
        )

        print(f"Saved: {output_path}")

if __name__=='__main__':
    test()
    test_3d()
    preview()
