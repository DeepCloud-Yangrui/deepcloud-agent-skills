"""Small editable project ledger; no approval state machine or generator backend."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import uuid

from PIL import Image, ImageOps


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(root):
    state = json.loads((Path(root)/'project.json').read_text(encoding='utf-8'))
    if state.get('schema') != 'finall-folkstoryphoto/1':
        raise ValueError('unsupported project schema')
    return state


def save(root, state):
    path = Path(root)/'project.json'
    temp = path.with_name('project-'+uuid.uuid4().hex+'.tmp')
    temp.write_text(json.dumps(state,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    temp.replace(path)


def init(root, title):
    root=Path(root)
    if root.exists() and any(root.iterdir()):
        raise ValueError('project directory must be new or empty')
    root.mkdir(parents=True,exist_ok=True)
    for folder in ('base','prompts'): (root/folder).mkdir()
    state={'schema':'finall-folkstoryphoto/1','title':title,'mode':'character_pov',
           'aspect_ratio':'9:16','order':[],'shots':{},'decisions':[],
           'next_action':'写故事与分镜；记录已有用户决定',
           'publication':{'notice':'AI生成，故事为虚构。','description':''}}
    save(root,state)
    return root


def identifier(value):
    if not re.fullmatch(r'[A-Za-z0-9_-]+',value):
        raise ValueError('ID must use letters, numbers, underscore or hyphen')


def register(root, sid, segment, source, dependencies):
    root=Path(root)
    identifier(sid); identifier(segment)
    state=load(root)
    for dep in dependencies:
        if dep == sid or dep not in state['shots']:
            raise ValueError('dependency must be an existing different shot')
    with Image.open(source) as img:
        oriented=ImageOps.exif_transpose(img)
        oriented.load()
        size=list(oriented.size)
    shot=state['shots'].get(sid)
    if shot and (shot['segment'] != segment or shot['depends_on'] != dependencies):
        raise ValueError('edit shot metadata explicitly before registering with different dependencies')
    if shot is None:
        shot={'segment':segment,'depends_on':dependencies,'candidates':[],
              'selected':None,'needs_review':False,'issues':[], 'review':{}}
        state['shots'][sid]=shot
        if sid not in state['order']: state['order'].append(sid)
    relative=f'base/{sid}-{uuid.uuid4().hex}.png'
    # Preserve original bytes and actual suffix; never overwrite a previous candidate.
    relative=str(Path(relative).with_suffix(Path(source).suffix or '.img')).replace('\\','/')
    shutil.copyfile(source,root/relative)
    shot['candidates'].append({'file':relative,'sha256':digest(root/relative),'size':size,'crop':None})
    state['next_action']=f'检查 {sid} 新候选；采用前保留原 selected'
    save(root,state)
    return relative


def impact(root, ids, reason):
    state=load(root)
    affected=set(ids)
    if not reason.strip() or not affected or not affected <= set(state['shots']):
        raise ValueError('provide known shots and a concrete change reason')
    while True:
        expanded=affected | {sid for sid,s in state['shots'].items() if affected.intersection(s['depends_on'])}
        if expanded == affected: break
        affected=expanded
    for sid in affected:
        state['shots'][sid]['needs_review']=True
        state['shots'][sid]['issues'].append(reason)
    state['next_action']='复查受影响镜头；保留旧文件和采用版本'
    save(root,state)
    return sorted(affected)


def checked_image(root, candidate):
    root=Path(root).resolve()
    path=(root/candidate['file']).resolve()
    if not path.is_relative_to(root): raise ValueError('candidate path escapes project')
    if not path.is_file(): raise ValueError('candidate missing')
    if digest(path) != candidate['sha256']: raise ValueError('candidate file changed')
    with Image.open(path) as opened:
        image=ImageOps.exif_transpose(opened).convert('RGB')
    if image.width >= image.height: raise ValueError('landscape image requires regeneration')
    if image.width*16 != image.height*9:
        crop=candidate.get('crop') or {}
        box=crop.get('box',[])
        if crop.get('reviewed') is not True or crop.get('source_sha256') != candidate['sha256']:
            raise ValueError('non-9:16 image requires reviewed crop or regeneration')
        if len(box)!=4 or any(type(x) is not int for x in box): raise ValueError('invalid crop box')
        l,t,r,b=box
        if not (0<=l<r<=image.width and 0<=t<b<=image.height and (r-l)*16==(b-t)*9):
            raise ValueError('crop must be in bounds and 9:16')
        image=image.crop(box)
    return image


def selected_candidate(shot):
    return next((c for c in shot['candidates'] if c['file']==shot['selected']),None)


def check(root):
    state=load(root)
    problems=[]
    order=state['order']
    if not order or len(order)!=len(set(order)) or set(order)!=set(state['shots']):
        problems.append('order must include every shot exactly once')
    if state.get('aspect_ratio')!='9:16': problems.append('output profile must be 9:16')
    for sid,shot in state['shots'].items():
        if any(d not in state['shots'] or d==sid for d in shot['depends_on']):
            problems.append(f'{sid}: invalid dependency')
        if shot['needs_review'] or shot['issues']: problems.append(f'{sid}: unresolved changes/issues')
        review=shot.get('review',{})
        if not all(review.get(k) is True for k in ('story','continuity','visual')) or not review.get('note','').strip():
            problems.append(f'{sid}: visual segment review required')
        candidate=selected_candidate(shot)
        if candidate is None:
            problems.append(f'{sid}: no selected registered candidate')
            continue
        if review.get('file')!=candidate['file'] or review.get('sha256')!=candidate['sha256']:
            problems.append(f'{sid}: review must refer to selected candidate bytes')
        if review.get('crop_box') != (candidate.get('crop') or {}).get('box'):
            problems.append(f'{sid}: crop review must refer to current crop box')
        try: checked_image(root,candidate).close()
        except (OSError,ValueError,KeyError) as exc: problems.append(f'{sid}: {exc}')
    notice=state.get('publication',{}).get('notice','')
    if 'AI' not in notice or '虚构' not in notice: problems.append('AI/fiction notice missing')
    return problems


def release(root):
    root=Path(root)
    problems=check(root)
    if problems: raise ValueError('; '.join(problems))
    state=load(root)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:8]
    stage=root/('release-pending-'+stamp)
    stage.mkdir()
    entries=[]
    try:
        for i,sid in enumerate(state['order'],1):
            identifier(sid)
            shot=state['shots'][sid]
            candidate=selected_candidate(shot)
            image=checked_image(root,candidate)
            name=f'{i:03}-{sid}.png'
            image.resize((1080,1920),Image.Resampling.LANCZOS).save(stage/name)
            image.close()
            with Image.open(stage/name) as final:
                final.load()
                if final.size!=(1080,1920) or final.mode!='RGB': raise ValueError('output verification failed')
            entries.append({'shot':sid,'file':name,'source':candidate,'sha256':digest(stage/name)})
        manifest={'title':state['title'],'publication':state['publication'],'images':entries}
        (stage/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
        out=root/('final-'+stamp)
        stage.rename(out)
    except Exception:
        # Failed staging is kept for diagnosis; it is never presented as final.
        raise
    state['next_action']='已导出；若继续改动，生成新的发布目录'
    state['last_release']=out.name
    save(root,state)
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('init'); p.add_argument('project',type=Path); p.add_argument('title')
    p=sub.add_parser('register'); p.add_argument('project',type=Path); p.add_argument('shot'); p.add_argument('segment'); p.add_argument('source',type=Path); p.add_argument('--depends-on',nargs='*',default=[])
    p=sub.add_parser('impact'); p.add_argument('project',type=Path); p.add_argument('shots',nargs='+'); p.add_argument('--reason',required=True)
    for cmd in ('check','status','release'):
        p=sub.add_parser(cmd); p.add_argument('project',type=Path)
    a=parser.parse_args()
    if a.command=='init': result=str(init(a.project,a.title))
    elif a.command=='register': result=register(a.project,a.shot,a.segment,a.source,a.depends_on)
    elif a.command=='impact': result=impact(a.project,a.shots,a.reason)
    elif a.command=='release': result=str(release(a.project))
    elif a.command=='status': result=load(a.project)
    else:
        result=check(a.project)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 1 if result else 0
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0


if __name__=='__main__':
    raise SystemExit(main())
