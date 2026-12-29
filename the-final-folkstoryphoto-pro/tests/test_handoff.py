import importlib.util
import json
from pathlib import Path
import shutil
import unittest
import uuid
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


class HandoffTests(unittest.TestCase):
    def test_objective_prompt_survives_release_and_export(self):
        work = ROOT / 'tests/_runtime' / uuid.uuid4().hex
        work.mkdir(parents=True)
        self.addCleanup(lambda: shutil.rmtree(work))
        def module(name):
            spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / (name + '.py'))
            obj = importlib.util.module_from_spec(spec); spec.loader.exec_module(obj)
            return obj
        project, exporter = module('project'), module('export_motion')
        root = work / 'project'; project.init(root, '客观机位交接')
        source = work / 'source.png'; Image.new('RGB', (90,160), 'gray').save(source)
        project.register(root, 'S01', 'A', source, [])
        state = project.load(root); shot = state['shots']['S01']; candidate = shot['candidates'][0]
        state['decisions'] = ['objective_allowed; S01 is an invisible objective view']
        shot['selected'] = candidate['file']
        shot['review'] = {'file':candidate['file'], 'sha256':candidate['sha256'], 'crop_box':None,
                          'visual':True, 'continuity':True, 'story':True, 'note':'synthetic workflow test only'}
        project.save(root,state)
        release = project.release(root)
        prompt = 'Invisible objective view from behind the character. One slight weight shift. No turn or reveal.'
        motion = work / 'motion.json'
        motion.write_text(json.dumps({'S01':{'motion':'重心轻移','keep':'背后客观机位','boundary':'不转身揭示',
                                             'audio':'静音','prompt':prompt,'duration':5}}, ensure_ascii=False), encoding='utf-8')
        bundle = exporter.export_bundle(release,motion,work/'handoff')
        data = json.loads((bundle/'handoff.json').read_text(encoding='utf-8'))
        self.assertEqual(data['schema'],'deepcloud-motion/1')
        self.assertEqual(data['shots'][0]['prompt'],prompt)
        self.assertEqual(data['shots'][0]['keep'],'背后客观机位')
        self.assertEqual(exporter.sha(bundle/data['shots'][0]['image']),data['shots'][0]['sha256'])
        (release/'001-S01.png').write_bytes(b'changed')
        with self.assertRaises(ValueError): exporter.export_bundle(release,motion,work/'bad')


if __name__ == '__main__': unittest.main()
