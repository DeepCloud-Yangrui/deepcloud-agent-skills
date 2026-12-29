"""Export an immutable, portable motion handoff from a reviewed image release."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import uuid


def read(path): return json.loads(Path(path).read_text(encoding='utf-8'))
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def export_bundle(release, motion_file, destination):
    release, destination = Path(release).resolve(), Path(destination).resolve()
    if destination.exists(): raise ValueError('destination already exists')
    manifest, motion = read(release/'manifest.json'), read(motion_file)
    entries = manifest['images']
    ids = [e['shot'] for e in entries]
    if not ids or len(ids) != len(set(ids)) or set(ids) != set(motion):
        raise ValueError('motion records must cover every released shot exactly once')
    shots=[]
    for entry in entries:
        sid=entry['shot']
        if not re.fullmatch(r'[A-Za-z0-9_-]+', sid): raise ValueError('invalid shot ID')
        source=(release/entry['file']).resolve()
        if not source.is_relative_to(release) or sha(source)!=entry['sha256']:
            raise ValueError('released image missing or changed')
        detail=motion[sid]
        for key in ('motion','keep','boundary','audio','prompt'):
            if not isinstance(detail.get(key),str) or not detail[key].strip():
                raise ValueError(f'{sid}: missing {key}')
        duration=detail.get('duration',5)
        if type(duration) not in (int,float) or not 4<=duration<=15: raise ValueError('duration must be 4..15 seconds')
        shots.append({'id':sid,'image':f'images/{sid}{source.suffix.lower()}',
                      'sha256':entry['sha256'], **{k:detail[k] for k in ('motion','keep','boundary','audio','prompt')},
                      'duration':duration})
    destination.parent.mkdir(parents=True,exist_ok=True)
    stage=destination.with_name(destination.name+'.pending-'+uuid.uuid4().hex[:8])
    (stage/'images').mkdir(parents=True)
    for entry,shot in zip(entries,shots):
        shutil.copyfile(release/entry['file'],stage/shot['image'])
        if sha(stage/shot['image'])!=shot['sha256']: raise ValueError('source changed during export')
    data={'schema':'deepcloud-motion/1','title':manifest['title'],
          'publication':manifest['publication'],'shots':shots}
    (stage/'handoff.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    rows=[f"# {manifest['title']}\n",'AI生成，故事为虚构。\n']
    for s in shots:
        rows.append(f"## {s['id']}\n动作：{s['motion']}\n保持：{s['keep']}\n边界：{s['boundary']}\n声音：{s['audio']}\n")
    (stage/'shots.md').write_text('\n'.join(rows),encoding='utf-8')
    stage.rename(destination)
    return destination


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('release',type=Path); p.add_argument('motion_json',type=Path); p.add_argument('destination',type=Path)
    a=p.parse_args(); print(export_bundle(a.release,a.motion_json,a.destination))
