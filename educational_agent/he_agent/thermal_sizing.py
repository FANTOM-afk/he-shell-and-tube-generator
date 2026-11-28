"""Illustrative 1-shell/2-tube-pass water calculation, constant cp."""
import math

def thermal_size(v, settings):
    hi, ho = v['hot_inlet_C'], v['hot_outlet_C']
    ci, co = v['cold_inlet_C'], v['cold_outlet_C']
    if not hi > ho or not co > ci:
        raise ValueError('Hot water must cool and cold water must heat.')
    cp = settings['cp_water_J_kgK']
    qh = v['hot_mass_flow_kg_s'] * cp * (hi - ho)
    qc = v['cold_mass_flow_kg_s'] * cp * (co - ci)
    mismatch = abs(qh - qc) / max(qh, qc)
    if mismatch > settings['energy_balance_relative_tolerance']:
        raise ValueError('Energy balance failed; check flow rates and temperatures.')
    d1, d2 = hi - co, ho - ci
    if min(d1, d2) <= 0:
        raise ValueError('Counterflow terminal temperature differences must be positive.')
    lmtd = d1 if math.isclose(d1, d2) else (d1 - d2) / math.log(d1 / d2)
    p, r = (co - ci) / (hi - ci), (hi - ho) / (co - ci)
    s = math.sqrt(r*r + 1)
    a, b = 2 - p * (r + 1 - s), 2 - p * (r + 1 + s)
    if not 0 < p < 1 or 1 - p*r <= 0 or min(a, b) <= 0:
        raise ValueError('The 1-2 correction factor is outside its supported domain.')
    if math.isclose(r, 1, abs_tol=1e-8):
        factor = s*p / ((1-p) * math.log(a/b))
    else:
        factor = s * math.log((1-p)/(1-p*r)) / ((r-1)*math.log(a/b))
    if not 0 < factor <= 1 or factor <= settings['minimum_F']:
        raise ValueError('F does not exceed the configured minimum; review the arrangement.')
    q = (qh + qc) / 2
    return {'Q_W': q, 'Q_hot_W': qh, 'Q_cold_W': qc,
            'balance_relative_error': mismatch, 'LMTD_K': lmtd, 'F': factor,
            'area_m2': q / (v['U_dirty_W_m2K'] * factor * lmtd)}
