"""Chạy ba phiên pytest độc lập; chỉ PASS nếu cả ba phiên đạt."""
import csv
import subprocess
import sys
from datetime import datetime
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent


def main():
    root = ROOT / 'reports' / datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    root.mkdir(parents=True)
    rows = []
    for i in range(1, 4):
        folder = root / f'run_{i}'
        folder.mkdir()
        xml = folder / 'results.xml'
        args = [sys.executable, '-m', 'pytest', f'--html={folder / "report.html"}',
                '--self-contained-html', f'--junitxml={xml}',
                f'--evidence-dir={folder / "screenshots"}', *sys.argv[1:]]
        print(f'=== Lần {i}/3 ===', flush=True)
        code = subprocess.run(args, cwd=ROOT).returncode
        tests = failures = errors = skipped = None
        if xml.exists():
            suites = ET.parse(xml).getroot().findall('.//testsuite')
            if suites:
                tests, failures, errors, skipped = (sum(int(s.get(k, 0)) for s in suites)
                                                    for k in ('tests', 'failures', 'errors', 'skipped'))
        passed = code == 0 and tests == 15 and failures == errors == skipped == 0
        status = 'PASS' if passed else 'FAIL/INCOMPLETE'
        rows.append([i, code, tests, failures, errors, skipped, status, str(folder / 'report.html')])
    with (root / 'summary.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(['run', 'exit_code', 'tests', 'failures', 'errors', 'skipped', 'status', 'html_path'])
        writer.writerows(rows)
    print(f'Kết quả: {root / "summary.csv"}')
    return 0 if all(r[6] == 'PASS' for r in rows) else 1

if __name__ == '__main__':
    sys.exit(main())
