"""Readable bilingual report, using only saved solver numbers."""
import json

def render_calculation_report(result, language='fa'):
    t, g = result['thermal'], result['geometry']
    title = 'گزارش نمونهٔ آموزشی' if language == 'fa' else 'Educational calculation report'
    lines = ['# ' + title, '', '> Educational preliminary sizing; not a fabrication design.', '',
             '| Quantity | Value | Unit |', '|---|---:|---|']
    for key, unit in [('Q_W','W'), ('LMTD_K','K'), ('F',''), ('area_m2','m²')]:
        lines.append(f'| {key} | {t[key]:.6g} | {unit} |')
    lines += [f"| tube_count | {g['tube_count']} | |",
              f"| shell_inside_diameter | {g['shell_inside_diameter_m']:.6g} | m |", '',
              '$$Q=\\dot m c_p\\Delta T,\\qquad A=\\frac{Q}{U_d F\\Delta T_{lm}}$$', '',
              '## Assumptions', '']
    lines.extend('- ' + item for item in result['assumptions'])
    lines += ['', '## Input data (SI JSON)', '', '```json',
              json.dumps(result['inputs'], ensure_ascii=False, indent=2), '```']
    return '\n'.join(lines)
