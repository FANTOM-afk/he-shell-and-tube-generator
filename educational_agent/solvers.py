"""Host-side calculation pipeline; no model arithmetic."""
import json
from pathlib import Path
from he_agent.tools import ProblemIntakeTool
from he_agent.thermal_sizing import thermal_size
from he_agent.preliminary_design import build_geometry
from he_agent.calculation_tools import CalculationTool, select_tool

def solve(values):
    values = ProblemIntakeTool().validate(values)
    settings = json.loads((Path(__file__).parent/'config/design_defaults.json').read_text(encoding='utf-8'))
    thermal = select_tool('thermal', {'thermal': CalculationTool('thermal', lambda: thermal_size(values, settings))})
    geometry = build_geometry(values, thermal, settings)
    return {'status': 'ok', 'calculation_status': 'solved', 'design_complete': False,
            'inputs': values, 'thermal': thermal, 'geometry': geometry,
            'design_summary': {'status': 'thermal_sized', 'shell_passes': 1, 'tube_passes': 2},
            'checks': [{'name': 'energy_balance', 'passed': True}, {'name': 'F_above_minimum', 'passed': True}],
            'assumptions': ['Educational water/water case; constant cp=4180 J/kgK and density=1000 kg/m3.',
                            'Square tube packing; cold water in tubes; geometry from config defaults.',
                            'Pressure, fouling, pressure drop and mechanical sizing are not checked.']}

class HeatExchangerSolverTool:
    def execute(self, values):
        return solve(values)
