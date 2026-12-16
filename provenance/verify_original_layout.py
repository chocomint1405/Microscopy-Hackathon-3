from pathlib import Path
import hashlib
root=Path(__file__).resolve().parent
rows=(root/'SHA256.txt').read_text(encoding='utf8').splitlines()
for row in rows:
    digest,name=row.split('  ',1)
    path=root/name
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
        raise SystemExit('Missing or modified file: '+name)
print('Verified',len(rows),'files')
