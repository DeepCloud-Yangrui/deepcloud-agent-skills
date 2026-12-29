import importlib.util
import json
from pathlib import Path
import shutil
import unittest
import uuid

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.work = ROOT / 'tests' / '_runtime' / uuid.uuid4().hex
        self.work.mkdir(parents=True)
        script = ROOT / 'scripts' / 'project.py'
        self.assertTrue(script.exists(), 'project helper not implemented')
        loader = importlib.util.spec_from_file_location('light_project', script)
        self.api = importlib.util.module_from_spec(loader)
        loader.loader.exec_module(self.api)
        self.project = self.work / 'story'
        self.api.init(self.project, '四镜日常')

    def tearDown(self):
        shutil.rmtree(self.work, ignore_errors=True)

    def pic(self, name='source.png', size=(90,160), color='red'):
        p = self.work / name
        Image.new('RGB', size, color).save(p)
        return p

    def register(self, sid='S01', deps=None):
        return self.api.register(self.project, sid, 'A', self.pic(), deps or [])

    def adopt(self, sid):
        state = self.api.load(self.project)
        shot = state['shots'][sid]
        shot['selected'] = shot['candidates'][-1]['file']
        shot['review'] = {'story':True, 'continuity':True, 'visual':True, 'note':'人工看图通过',
                          'file':shot['selected'],'sha256':shot['candidates'][-1]['sha256']}
        self.api.save(self.project,state)

    def test_versions_and_resume(self):
        self.register()
        self.register()
        state = self.api.load(self.project)
        versions = state['shots']['S01']['candidates']
        self.assertEqual(len(versions),2)
        self.assertNotEqual(versions[0]['file'],versions[1]['file'])
        self.assertTrue((self.project / versions[0]['file']).exists())
        self.assertTrue(self.api.check(self.project))

    def test_release_checks_review_hash_and_output(self):
        self.register()
        with self.assertRaises(ValueError): self.api.release(self.project)
        self.adopt('S01')
        out = self.api.release(self.project)
        with Image.open(out / '001-S01.png') as img: self.assertEqual(img.size,(1080,1920))
        candidate = self.api.load(self.project)['shots']['S01']['selected']
        Image.new('RGB',(90,160),'blue').save(self.project/candidate)
        with self.assertRaisesRegex(ValueError,'changed'): self.api.release(self.project)

    def test_crop_requires_explicit_verified_box(self):
        self.api.register(self.project,'S01','A',self.pic(size=(100,160)),[])
        self.adopt('S01')
        with self.assertRaisesRegex(ValueError,'crop'): self.api.release(self.project)
        state = self.api.load(self.project)
        candidate = state['shots']['S01']['candidates'][0]
        candidate['crop'] = {'box':[5,0,95,160], 'source_sha256':candidate['sha256'], 'reviewed':True}
        state['shots']['S01']['review']['crop_box'] = [5,0,95,160]
        self.api.save(self.project,state)
        self.assertTrue((self.api.release(self.project)/'001-S01.png').exists())

    def test_changed_crop_requires_new_review(self):
        self.api.register(self.project,'S01','A',self.pic(size=(100,160)),[])
        self.adopt('S01')
        state = self.api.load(self.project)
        candidate = state['shots']['S01']['candidates'][0]
        candidate['crop'] = {'box':[5,0,95,160], 'source_sha256':candidate['sha256'], 'reviewed':True}
        state['shots']['S01']['review']['crop_box'] = [5,0,95,160]
        self.api.save(self.project,state)
        self.assertEqual(self.api.check(self.project), [])
        candidate['crop']['box'] = [0,0,90,160]
        self.api.save(self.project,state)
        with self.assertRaisesRegex(ValueError,'crop review'): self.api.release(self.project)

    def test_impact_preserves_images_and_marks_only_dependents(self):
        self.register('S01')
        self.register('S02',['S01'])
        self.register('S03',['S02'])
        self.register('S04')
        for sid in ['S01','S02','S03','S04']: self.adopt(sid)
        changed=self.api.impact(self.project,['S01'],'门牌变化')
        self.assertEqual(set(changed),{'S01','S02','S03'})
        state=self.api.load(self.project)
        self.assertFalse(state['shots']['S04']['needs_review'])
        self.assertTrue((self.project/state['shots']['S01']['selected']).exists())

    def test_refuses_duplicate_init_and_path_escape(self):
        with self.assertRaises(ValueError): self.api.init(self.project,'again')
        with self.assertRaises(ValueError): self.register('../outside')
        self.register()
        self.adopt('S01')
        state=self.api.load(self.project)
        state['shots']['S01']['selected']='../source.png'
        self.api.save(self.project,state)
        with self.assertRaises(ValueError): self.api.release(self.project)

    def test_old_review_cannot_approve_new_selection(self):
        self.register(); self.adopt('S01'); self.register()
        state=self.api.load(self.project)
        state['shots']['S01']['selected']=state['shots']['S01']['candidates'][-1]['file']
        self.api.save(self.project,state)
        with self.assertRaisesRegex(ValueError,'review must refer'): self.api.release(self.project)

    def test_unproduced_planned_shot_blocks_partial_release(self):
        self.register(); self.adopt('S01')
        state=self.api.load(self.project); state['order'].append('S02')
        self.api.save(self.project,state)
        with self.assertRaisesRegex(ValueError,'order'): self.api.release(self.project)


if __name__ == '__main__': unittest.main()
