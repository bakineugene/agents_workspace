"""Offline smoke tests for the installer, run as an ordinary user."""
import os
from pathlib import Path
import re
import subprocess
import tempfile

from notebooks import PROFILES, ROOT

with tempfile.TemporaryDirectory() as home:
    for key, profile in PROFILES.items():
        cmd = ['bash', 'install.sh', '--notebook-only']
        if key != 'ferro':
            cmd.extend(['--profile', key])
        book = Path(home)/'Agents'/profile['folder']
        for attempt in range(2):
            subprocess.run(cmd, cwd=ROOT, env=dict(os.environ, HOME=home), check=True)
            index = book/'Главная.txt'
            if not attempt:
                index.write_text(index.read_text()+'\nЛичная запись\n')
            assert index.read_text().endswith('Личная запись\n')
        assert {p.parent.name for p in (book/'.agents/skills').glob('*/SKILL.md')} == set(profile['skills'])
        if key in ('general', 'electronics'):
            for page in book.rglob('*.txt'):
                for link in re.findall(r'\[\[:([^|\]]+)', page.read_text()):
                    assert (book/(link.replace(':', '/')+'.txt')).is_file(), (page, link)
