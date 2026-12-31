from pathlib import Path
for file in ['arms.py','poles.py','hammers.py','run.py']:
    f=Path(__file__).with_name(file)
    if f.exists():exec(compile(f.read_text(encoding='utf-8-sig'),file,'exec'))
