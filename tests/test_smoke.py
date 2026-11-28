"""Offline behavior checks; no provider keys or network calls."""
from copy import deepcopy
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT/'educational_agent'
sys.path.insert(0, str(PROJECT))
os.environ['AGENT_MODE'] = 'demo'
os.environ['GAPGPT_IMAGE_ENABLED'] = 'false'

from app import ask_agent
from solvers import solve
from he_agent.preliminary_design import save_schematic
from server import ChatService, ChatStore

spec = importlib.util.spec_from_file_location('desktop_setup', ROOT/'setup_desktop.py')
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


class OfflineChecks(unittest.TestCase):
    def setUp(self):
        self.case = json.loads((PROJECT/'examples/water_case.json').read_text(encoding='utf-8'))

    def test_reference_case(self):
        result = solve(self.case)
        self.assertEqual(result['thermal']['Q_W'], 6688000)
        self.assertAlmostEqual(result['thermal']['LMTD_K'], 10/math.log(1.5))
        self.assertAlmostEqual(result['thermal']['F'], 0.9420462019214285)
        self.assertAlmostEqual(result['thermal']['area_m2'], 287.8574997167259)
        self.assertEqual(result['geometry']['tube_count'] % 2, 0)
        self.assertGreaterEqual(result['geometry']['provided_area_m2'], result['thermal']['area_m2'])

    def test_changed_flows_and_equal_terminal_differences(self):
        changed = deepcopy(self.case)
        changed['hot_mass_flow_kg_s'] *= 2
        changed['cold_mass_flow_kg_s'] *= 2
        self.assertEqual(solve(changed)['thermal']['Q_W'], 13376000)
        changed = dict(self.case, hot_inlet_C=80, hot_outlet_C=60, cold_inlet_C=20,
                       cold_outlet_C=40, cold_mass_flow_kg_s=80)
        self.assertEqual(solve(changed)['thermal']['LMTD_K'], 40)

    def test_invalid_cases_are_blocked(self):
        for change in ({'cold_mass_flow_kg_s':100}, {'tube_passes':3},
                       {'U_dirty_W_m2K':-1}, {'hot_inlet_C':float('nan')}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                solve(dict(self.case, **change))

    def test_drawing_and_offline_boundary(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            result = solve(self.case)
            svg = ET.parse(save_schematic(result, folder/'drawing.svg')).getroot()
            self.assertEqual(len(svg.findall('.//{http://www.w3.org/2000/svg}circle')),
                             result['geometry']['tube_count']+1)
            answer = ask_agent([{'role':'user','content':'/demo'}], folder/'demo', language='en')
            self.assertIn('fixed teaching example', answer)
            ask_agent([{'role':'user','content':'hot water 999 kg/s'}], folder/'text')
            self.assertFalse((folder/'text/calculation_result.json').exists())

    def test_queue_persistence_and_artifacts(self):
        with tempfile.TemporaryDirectory() as temp:
            service = ChatService(temp)
            try:
                key = service.submit(None, '/demo', language='en')
                with service.lock:
                    future = service.futures.get(key)
                if future:
                    future.result(timeout=15)
                row = service.store.message(key)
                self.assertEqual(row['status'], 'complete')
                self.assertEqual(set(service.artifacts(key)), {'intake','calculation','report','drawing'})
                service.store.rename(row['chat_id'], 'Reference case')
                self.assertEqual(ChatStore(temp).chat(row['chat_id'])['title'], 'Reference case')
            finally:
                service.close()

    def test_manifest_and_preserved_desktop_files(self):
        manifest = json.loads((PROJECT/'project_manifest.json').read_text(encoding='utf-8'))
        for name, digest in manifest['files'].items():
            with self.subTest(file=name):
                self.assertEqual(setup.payload_sha256(PROJECT/name), digest)
        with tempfile.TemporaryDirectory() as temp:
            first = setup.prepare(PROJECT, Path(temp))
            sentinel = first/'existing_user_file.txt'
            sentinel.write_text('keep')
            second = setup.prepare(PROJECT, Path(temp))
            self.assertNotEqual(first, second)
            self.assertEqual(sentinel.read_text(), 'keep')
            self.assertEqual((first/'.env').read_bytes(), (PROJECT/'.env.example').read_bytes())
            self.assertFalse((first/'.venv').exists())

    def test_path_traversal_is_rejected(self):
        for name in ('../.env','C:/secret','/absolute','a\\b'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                setup.checked_relative(name)

    def test_manifest_hash_is_stable_across_git_line_endings(self):
        with tempfile.TemporaryDirectory() as temp:
            a, b = Path(temp)/'lf.py', Path(temp)/'crlf.py'
            a.write_bytes(b'print(1)\n')
            b.write_bytes(b'print(1)\r\n')
            self.assertEqual(setup.payload_sha256(a), setup.payload_sha256(b))


if __name__ == '__main__':
    unittest.main()
