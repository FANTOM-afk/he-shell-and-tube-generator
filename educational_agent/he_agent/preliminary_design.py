"""Simplified square packing; complete original SVG renderer follows."""
import math
from pathlib import Path
from xml.sax.saxutils import escape

class DesignError(ValueError):
    pass

def tube_centers(g):
    return g['tube_centers_m']

def build_geometry(v, thermal, d):
    outer = d['tube_outer_diameter_m']
    inner = outer - 2*d['tube_wall_thickness_m']
    length = d['tube_total_length_m']
    effective = length - 2*(d['tube_projection_each_end_m'] + d['tubesheet_thickness_each_m'])
    if min(inner, effective) <= 0:
        raise DesignError('Tube wall or effective length is invalid.')
    n = max(2, 2*math.ceil(thermal['area_m2'] / (math.pi*outer*effective) / 2))
    pitch, lane = outer*d['pitch_ratio'], d['partition_lane_m']
    if pitch < outer or lane < 0:
        raise DesignError('Tube pitch must avoid overlap and the lane must be nonnegative.')
    columns = math.ceil(math.sqrt(n))
    # Mirror pairs give equal numbers of tubes in the two passes.
    points = []
    for k in range(n//2):
        x = (k % columns - (columns - 1)/2)*pitch
        y = lane/2 + outer/2 + (k//columns)*pitch
        points.extend([[x, y], [x, -y]])
    diameter = 2*max(math.hypot(x,y) + outer/2 for x,y in points) + d['bundle_shell_diametral_clearance_m']
    velocity = v['cold_mass_flow_kg_s'] / d['density_water_kg_m3'] / ((n/2)*math.pi*inner**2/4)
    return {'status': 'preliminary', 'tube_count': n, 'tube_passes': 2, 'shell_passes': 1,
        'tube_centers_m': points, 'tube_layout': 'square', 'tube_side': 'cold',
        'tube_outer_diameter_m': outer, 'tube_inner_diameter_m': inner,
        'tube_total_length_m': length, 'effective_tube_length_m': effective,
        'shell_inside_diameter_m': diameter, 'pass_partition_lane_m': lane,
        'required_area_m2': thermal['area_m2'], 'provided_area_m2': n*math.pi*outer*effective,
        'baffle_count': max(0, math.floor(effective/d['baffle_spacing_m'])-1),
        'baffle_spacing_m': d['baffle_spacing_m'], 'baffle_cut_fraction': d['baffle_cut_fraction'],
        'tube_velocity_m_s': velocity}


def save_schematic(result, path):
    """Render an explicit packing cross-section and a labelled schematic side view."""
    geometry = result.get("geometry")
    if not geometry or geometry.get("status") != "preliminary":
        raise DesignError("No preliminary geometry is available for drawing.")
    g = geometry
    points = tube_centers(g)
    if len(points) != g["tube_count"]:
        raise DesignError("Drawing tube count does not match the calculated geometry.")
    shell = g["shell_inside_diameter_m"]
    scale = 290 / shell
    cx, cy = 200, 245
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="620" viewBox="0 0 1100 620">',
           '<rect width="1100" height="620" fill="#f7fafc"/>',
           '<g font-family="Arial,sans-serif" fill="#193448">',
           '<text x="30" y="35" font-size="22">Preliminary shell-and-tube geometry</text>',
           '<text x="30" y="62" font-size="14">Trial dimensions and assumptions; mechanical and hydraulic checks pending</text>',
           f'<circle cx="{cx}" cy="{cy}" r="145" fill="white" stroke="#193448" stroke-width="2"/>']
    lane_pixels = g["pass_partition_lane_m"] * scale
    svg.append(f'<rect x="55" y="{cy-lane_pixels/2:.3f}" width="290" height="{lane_pixels:.3f}" fill="#e6edf2"/>')
    if g["tube_passes"] == 4:
        svg.append(f'<rect x="{cx-lane_pixels/2:.3f}" y="100" width="{lane_pixels:.3f}" height="290" fill="#e6edf2"/>')
    for x, y in points:
        color = "#2387b0" if y >= 0 else "#d76c45"
        svg.append(f'<circle cx="{cx+x*scale:.3f}" cy="{cy-y*scale:.3f}" r="{g["tube_outer_diameter_m"]*scale/2:.3f}" fill="none" stroke="{color}" stroke-width="0.65"/>')
    svg += [f'<text x="55" y="420" font-size="15">{g["tube_count"]} tubes; {g["tube_passes"]} passes; {escape(g["tube_layout"])} pitch</text>',
            f'<text x="55" y="445" font-size="15">Shell inside diameter: {shell*1000:.1f} mm</text>',
            '<rect x="435" y="150" width="610" height="160" rx="6" fill="white" stroke="#193448" stroke-width="2"/>',
            '<text x="435" y="125" font-size="16">Side view (schematic; transverse scale exaggerated)</text>']
    for fraction in (0.2, 0.4, 0.6, 0.8):
        y = 150 + 160 * fraction
        svg.append(f'<line x1="423" y1="{y}" x2="1057" y2="{y}" stroke="#2387b0" stroke-width="2"/>')
    # Show all baffles up to a readable bound; the actual count is labelled.
    shown = min(g["baffle_count"], 30)
    for i in range(shown):
        x = 445 + 590 * (i+1) / (shown+1)
        cut_pixels = 160 * g["baffle_cut_fraction"]
        y1, y2 = (150, 310-cut_pixels) if i % 2 == 0 else (150+cut_pixels, 310)
        svg.append(f'<line x1="{x:.2f}" y1="{y1}" x2="{x:.2f}" y2="{y2}" stroke="#909fac" stroke-width="3"/>')
    for x in (435, 1038):
        svg.append(f'<rect x="{x}" y="145" width="7" height="170" fill="#193448"/>')
    labels = [f'Tube OD / ID: {g["tube_outer_diameter_m"]*1000:.3f} / {g["tube_inner_diameter_m"]*1000:.3f} mm',
              f'Total / effective tube length: {g["tube_total_length_m"]:.3f} / {g["effective_tube_length_m"]:.3f} m',
              f'Required / provided outside area: {g["required_area_m2"]:.2f} / {g["provided_area_m2"]:.2f} m2',
              f'Baffles: {g["baffle_count"]}; spacing: {g["baffle_spacing_m"]:.3f} m; cut: {g["baffle_cut_fraction"]*100:.0f}%',
              f'Tube-side stream: {g["tube_side"]}; velocity: {g["tube_velocity_m_s"]:.3f} m/s']
    for index, label in enumerate(labels):
        svg.append(f'<text x="435" y="{355+index*26}" font-size="15">{escape(label)}</text>')
    svg += ['<text x="30" y="550" font-size="15">Cross-section uses calculated tube centers; side view omits header/nozzle design.</text>',
            '<text x="30" y="579" font-size="15">Preliminary drawing only; not a fabrication or code-compliance drawing.</text>', '</g></svg>']
    path = Path(path)
    path.write_text("\n".join(svg) + "\n", encoding="utf-8")
    return path

