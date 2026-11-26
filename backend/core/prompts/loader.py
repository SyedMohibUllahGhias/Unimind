"""Load version-controlled prompt sections from prompts.md."""
from functools import lru_cache
from pathlib import Path

PROMPTS_FILE = Path(__file__).with_name('prompts.md')

@lru_cache(maxsize=1)
def _sections():
    content = PROMPTS_FILE.read_text(encoding='utf-8')
    sections = {}
    current = None
    lines = []
    for line in content.splitlines():
        if line.startswith('# '):
            if current:
                sections[current] = '\n'.join(lines).strip()
            current = line[2:].strip().lower()
            lines = []
        elif current:
            lines.append(line)
    if current:
        sections[current] = '\n'.join(lines).strip()
    return sections

def get_prompt(section: str) -> str:
    key = section.strip().lower()
    try:
        return _sections()[key]
    except KeyError as exc:
        raise KeyError(f'Prompt section not found: {section}') from exc
