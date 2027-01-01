"""Run K3D's actual native wipe macros against a command recorder. No printer I/O."""
import ast
from configparser import RawConfigParser
import math
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SAVE = 'SAVE_GCODE_STATE NAME=STATE_WIPE_NOZZLE'
RESTORE = 'RESTORE_GCODE_STATE NAME=STATE_WIPE_NOZZLE MOVE=0'


def fail(message):
    raise ValueError(message)


class Status(dict):
    # Kalico resolves attribute lookups like status object queries.
    __getattr__ = dict.__getitem__


class Wipe:
    def __init__(self):
        self.out = []
        self.probes = iter([0.05, 0.05])
        self.halt_at = None
        self.p = Status(
            configfile={'settings': {'beacon': {}}},
            toolhead={'homed_axes': 'xyz', 'axis_minimum': (0, -2, -6), 'axis_maximum': (188, 184, 170)},
            beacon={'last_probe_result': None, 'last_z_result': 0, 'last_offset_result': {'delta': 0}},
        )
        cfg = RawConfigParser(strict=False, inline_comment_prefixes=('#', ';'))
        cfg.read([ROOT / 'printer.cfg', ROOT / 'custom/macros/wipe.cfg'])
        for section in ('gcode_macro _PRINTER_VARS', 'gcode_macro _WIPE_NOZZLE_STATE'):
            self.p[section] = {k[9:]: ast.literal_eval(v)
                               for k, v in cfg.items(section) if k.startswith('variable_')}
        self.macros = {}
        for section in cfg.sections():
            if section.startswith(('gcode_macro WIPE_NOZZLE', 'gcode_macro _WIPE_NOZZLE')):
                lines = cfg.get(section, 'gcode').splitlines()
                body = '\n'.join(s[1:] for s in lines if s.startswith('!'))
                self.macros[section.split()[1]] = compile(body, section, 'exec')

    def run(self, name='WIPE_NOZZLE', **params):
        context = dict(printer=self.p, params=params, emit=self.emit, math=math, raise_error=fail)
        exec(self.macros[name], context, {})

    def emit(self, command):
        self.out.append(command)
        op, *args = command.split()
        if op == self.halt_at:
            fail('simulated failure in ' + op)
        if op == 'PROBE':
            z = next(self.probes)
            self.p['beacon'].update(last_probe_result='ok' if z is not None else 'failed', last_z_result=z)
        elif op == 'SET_GCODE_VARIABLE':
            p = dict(s.split('=', 1) for s in args)
            self.p['gcode_macro ' + p['MACRO']][p['VARIABLE']] = ast.literal_eval(p['VALUE'])
        elif op in self.macros:
            self.run(op, **dict(s.split('=', 1) for s in args))


class WipeTests(unittest.TestCase):
    def test_no_motion_for_invalid_requests(self):
        for invalid in ('Beacon', 'XYZ', 'Y', 'X_START', 'WIPE_HEIGHT', 'MAX_ITERATIONS',
                        'PROBE_TOLERANCE', 'SLIDE_SPEED_MM_S', 'PASSES_PER_ITER', 'PROBE_SAMPLES'):
            with self.subTest(invalid=invalid):
                w = Wipe()
                args = {}
                if invalid == 'Beacon':
                    w.p['configfile']['settings'].clear()
                elif invalid == 'XYZ':
                    w.p['toolhead']['homed_axes'] = 'xy'
                else:
                    args[invalid] = {'Y': '-20', 'X_START': '140', 'WIPE_HEIGHT': '-0.1',
                                     'PROBE_TOLERANCE': 'nan'}.get(invalid, '0')
                with self.assertRaisesRegex(ValueError, 'WIPE_NOZZLE'):
                    w.run(**args)
                self.assertEqual(w.out, [])

    def test_no_followup_moves_on_bad_probe_status_or_height(self):
        for z in (None, math.inf, math.nan, 169, -7):
            with self.subTest(z=z):
                w = Wipe()
                w.probes = iter([z])
                with self.assertRaisesRegex(ValueError, 'WIPE_NOZZLE'):
                    w.run()
                probe = next(i for i, s in enumerate(w.out) if s.startswith('PROBE '))
                self.assertFalse(any(s.startswith('G0 ') for s in w.out[probe + 1:]))
                self.assertEqual(w.out[-1], RESTORE)

    def test_nested_errors_propagate_after_nonmoving_restore(self):
        for op in ('PROBE', 'SET_GCODE_VARIABLE', '_WIPE_NOZZLE_ITER', 'BEACON_OFFSET_COMPARE'):
            with self.subTest(op=op):
                w = Wipe()
                w.halt_at = op
                with self.assertRaisesRegex(ValueError, 'simulated failure'):
                    w.run(VERIFY_WITH_OFFSET_COMPARE='1')
                self.assertEqual(w.out.count(SAVE), 1)
                self.assertEqual(w.out.count(RESTORE), 1)
                self.assertEqual(w.out[-1], RESTORE)

    def test_clearance_tracks_configuration_and_limits(self):
        w = Wipe()
        w.p['gcode_macro _WIPE_NOZZLE_STATE']['clearance'] = 7
        w.run()
        self.assertEqual(w.out.count('G0 Z7 F1500'), 2)
        self.assertIn('G0 Z7.0500 F1500', w.out)
        w = Wipe()
        w.p['toolhead']['axis_maximum'] = (188, 184, 4)
        with self.assertRaisesRegex(ValueError, 'clearance'):
            w.run()
        self.assertEqual(w.out, [])

    def test_success_and_iteration_limit(self):
        for verify in ('0', '1'):
            for iterations in (1, 4):
                with self.subTest(verify=verify, iterations=iterations):
                    w = Wipe()
                    w.run(MAX_ITERATIONS=str(iterations), VERIFY_WITH_OFFSET_COMPARE=verify)
                    self.assertEqual(w.out[0], SAVE)
                    self.assertEqual(w.out[-1], RESTORE)
                    self.assertEqual(w.out.count(RESTORE), 1)
                    self.assertEqual(w.out.count('BEACON_OFFSET_COMPARE'), int(verify))
                    self.assertEqual(sum(s.startswith('PROBE ') for s in w.out), min(iterations, 2))
                    self.assertEqual(w.out.count('G0 X140.0000 F600'), 2)
                    self.assertEqual(w.out.count('G0 Z0.1500 F1500'), 1)


if __name__ == '__main__':
    unittest.main()
