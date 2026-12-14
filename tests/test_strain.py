import csv
import json
from pathlib import Path
import re
import unittest

import numpy as np
from src.strain import average, pick, simulate, sensitivity

ROOT = Path(__file__).resolve().parents[1]
C = json.loads((ROOT/'config/115.json').read_text())


def rows(name):
    with (ROOT/'results'/name).open() as f:
        return list(csv.DictReader(f))


class StrainTests(unittest.TestCase):
    def test_clean_centers(self):
        x, t, signal, _ = simulate(C)
        a,b = pick(x,signal[t == C['center_s']][0])
        self.assertEqual((x[a],x[b]),(-60,60))

    def test_windows(self):
        y = np.arange(7)**2
        self.assertAlmostEqual(average(y,3,3), (4+9+16)/3)
        for n in (0, 2, 9):
            with self.assertRaises(ValueError):
                average(y,3,n)

    def test_picks_and_summary(self):
        x,t,_,y = simulate(C)
        summary = json.loads((ROOT/'results/summary.json').read_text())
        self.assertEqual(summary['samples'], C['samples'])
        for row in rows('picks.csv'):
            n = int(row['samples'])
            p = y[abs(t-C['center_s']) <= n//2*C['dt_s']].mean(axis=0)
            a,b = [x[mask][p[mask].argmax()] for mask in (x<0,x>0)]
            self.assertEqual((a,b),(int(row['left_m']),int(row['right_m'])))
            self.assertEqual(b-a,int(row['spacing_m']))
            if n == C['samples']:
                self.assertEqual(b-a,summary['spacing_m'])

    def test_errors(self):
        x,t,signal,_ = simulate(C)
        errors = sensitivity(C,x,signal,int(np.argmin(abs(t-C['center_s']))))
        trial = rows('trials.csv')
        for row in rows('sensitivity.csv'):
            n = int(row['samples'])
            e = np.array([int(v['error_m']) for v in trial if int(v['samples']) == n])
            self.assertEqual(len(e), C['trials'])
            np.testing.assert_array_equal(e,errors[n])
            self.assertAlmostEqual(float(row['mae_m']),abs(e).mean(),places=3)
            self.assertAlmostEqual(float(row['p90_m']),np.quantile(abs(e),.9))

    def test_report(self):
        report = ROOT/'reports/115_strain.md'
        text = report.read_text()
        s = json.loads((ROOT/'results/summary.json').read_text())
        self.assertIn(f"{s['mae_m']:.2f}", text)
        self.assertIn(f"{s['spacing_m']} m",text)
        self.assertNotIn('import sys',text)
        self.assertEqual(text.count('.png)'),3)
        for md in (report, ROOT/'README.md',ROOT/'REPRODUCE.md'):
            for path in re.findall(r'\]\(([^)]+)\)',md.read_text()):
                self.assertTrue((md.parent/path.split('?')[0]).is_file(), path)
