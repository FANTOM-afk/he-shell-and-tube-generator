"""A minimal tool registry: the host permits known operations only."""
from dataclasses import dataclass

@dataclass
class CalculationTool:
    name: str
    operation: object

    def execute(self):
        return self.operation()

def execute_first(choices):
    tool = choices[0]
    return tool.name, tool.execute()

def select_tool(name, eligible):
    if name not in eligible:
        raise ValueError('The selected tool is not currently eligible.')
    return eligible[name].execute()

# Production uses cloud selection and rechecks eligibility before each call.
# Here the host supplies a fixed, readable sequence in solvers.py.
