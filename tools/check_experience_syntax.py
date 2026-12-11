#!/usr/bin/env python3
"""Check executable inline JavaScript without executing it or changing files."""
from pathlib import Path
import subprocess
from bs4 import BeautifulSoup

root = Path(__file__).resolve().parents[1]
soup = BeautifulSoup((root / 'index.html').read_text(), 'html.parser')
count = 0
for script in soup.find_all('script'):
    kind = script.get('type', '').lower()
    if script.get('src') or kind not in ['', 'module', 'text/javascript', 'application/javascript']:
        continue
    command = ['node', '--check']
    if kind == 'module':
        command.append('--input-type=module')
    subprocess.run(command, input=script.get_text(), text=True, check=True)
    count += 1
assert count, 'No executable field-test scripts found'
print(f'Field-test JavaScript syntax passed: {count} inline script(s)')
