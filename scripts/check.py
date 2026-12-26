"""Check relative document links and required repository files offline."""
from pathlib import Path
import re

for item in ('LICENSE', 'README.md', '.github/metadata.txt', '.gitignore'):
    assert Path(item).stat().st_size, item
for doc in Path('.').rglob('*.md'):
    for link in re.findall(r'\]\(([^)]+)\)', doc.read_text()):
        if not link.startswith(('https://', '#')):
            assert (doc.parent / link.split('#')[0]).exists(), (doc, link)
print('PASS documentation and local links')
