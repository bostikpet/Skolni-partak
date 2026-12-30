import unittest
from unittest.mock import patch
import policy as p


def files(*paths):
    return dict.fromkeys(paths,'100644')


def jobs(changes, release=False):
    return [dict(name=n,status='completed',conclusion='success',
                 steps=[dict(name='verify/'+n,conclusion='success')])
            for n in p.plan(changes,release)['tests']]


class Policy(unittest.TestCase):
    def check(self, f, j, audit=None, owner=None, release=False):
        return p.evaluate(f,j,tree='a'*40,audit_tree=audit,owner_tree=owner,distribution=release)

    def test_autonomous(self):
        for path in ('app/logic/Score.java','weekly/Home.inc','docs/notes/work.md'):
            f = files(path)
            self.assertEqual(self.check(f,jobs(f)), 'preview')

    def test_progress(self):
        old = '### APP-001\n**Stav — otevřeno.** Uchovat data.'
        for path,after in [('docs/HANDOVER.md',old+'\nOvěřeno'),('docs/ROADMAP.md',old.replace('otevřeno','testováno'))]:
            self.assertTrue(p.same_scope(path,old,after))
            self.assertFalse(p.same_scope(path,old,after.replace('Uchovat','Odstranit')))
        self.assertFalse(p.same_scope('docs/ROADMAP.md',old,old.replace('001','002')))

    def test_curriculum(self):
        for path,old in [('content/pri6/priroda.txt','@rostliny\nText'),
                         ('books/pri/a.json','{"id":"rostliny","text":"Text"}')]:
            self.assertTrue(p.same_scope(path,old,old.replace('Text','Oprava')))
            self.assertFalse(p.same_scope(path,old,old.replace('rostliny','houby')))
            self.assertFalse(p.same_scope(path,'',old))

    def test_functions(self):
        for path in ('app/ui/School.inc','weekly/Weekly.java','app/ui/Profil.java','plans/Sync.inc'):
            self.assertIn('data',p.plan(files(path))['reasons'])
        import tempfile,subprocess
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            import os
            original = Path.cwd()
            try:
                os.chdir(d)
                def git(*args):
                    return subprocess.check_output(['git',*args],text=True).strip()
                git('init','-q')
                def commit(body):
                    for path,value in body.items():
                        f=Path(path)
                        f.parent.mkdir(parents=True,exist_ok=True)
                        f.write_text(value)
                    git('add','.')
                    git('-c','user.name=Test','-c','user.email=test@example.org','commit','-qm','test')
                    return git('rev-parse','HEAD')
                a=commit({'docs/ROADMAP.md':'**Stav — otevřeno.** A','content/pri6/a.txt':'@id\nText','app/ui/X.java':'class X {}'})
                b=commit({'docs/ROADMAP.md':'**Stav — test.** A','content/pri6/a.txt':'@id\nOprava'})
                self.assertEqual(p.plan(p.changes(a,b))['level'],'routine')
                c=commit({'app/ui/X.java':'getSharedPreferences();'})
                self.assertIn('data',p.plan(p.changes(b,c))['reasons'])
                e=commit({'app/ui/X.java':'class X {}'})
                self.assertIn('data',p.plan(p.changes(c,e))['reasons'])
            finally:
                os.chdir(original)

    def test_previous(self):
        rows=[dict(asset=1),dict(asset=2)]
        get=lambda url:[dict(draft=False,assets=[dict(id=2,name='app.apk')])]
        verify=unittest.mock.Mock()
        self.assertEqual(p.previous_release(get,rows,verify),rows[1])
        verify.assert_called_once_with(get,rows[1])
        with self.assertRaises(ValueError):
            p.previous_release(get,rows[:1],verify)

    def test_controls(self):
        for path in ('AGENTS.md','docs/HANDOVER.md','docs/ROADMAP.md','.github/workflows/release.yml',
                     'fers/check.py','tools/check-source.sh','app/data/Grade.java',
                     'books/dej/a.json','private.jks','proposals/lite/policy.py'):
            f = files('docs/notes/work.md',path)
            for a,o in ((None,None),('a'*40,None),('b'*40,'a'*40),('a'*40,'b'*40)):
                with self.assertRaises(ValueError):
                    self.check(f,jobs(f),a,o)
            self.assertEqual(self.check(f,jobs(f),'a'*40,'a'*40),'preview')

    def test_no_skips(self):
        f = files('weekly/Home.inc')
        for n in range(len(jobs(f))):
            for fault in ('failure','skipped','cancelled','missing','duplicate','no-step','skipped-step'):
                j = jobs(f)
                if fault == 'missing':
                    j.pop(n)
                elif fault == 'duplicate':
                    j.append(j[n])
                elif fault == 'no-step':
                    j[n]['steps'] = []
                elif fault == 'skipped-step':
                    j[n]['steps'][0]['conclusion'] = 'skipped'
                else:
                    j[n]['conclusion'] = fault
                with self.assertRaises(ValueError):
                    self.check(f,j)

    def test_release(self):
        f = files('docs/notes/work.md')
        j = jobs(f,True)
        self.assertTrue({'clean-install','upgrade-previous','apk-identity','APP-001','APP-006'}
                        <= {x['name'] for x in j})
        for a,o,reason in ((None,None,'Ferda'),('a'*40,None,'owner'),('a'*40,'a'*40,'locked')):
            with self.assertRaisesRegex(ValueError,reason):
                self.check(f,j,a,o,True)

    def test_identity(self):
        for cert,package in [('0'*64,p.PACKAGE),(p.CERT,'other')]:
            with patch.object(p.subprocess,'check_output',side_effect=[
                    'Signer #1 certificate SHA-256 digest: '+cert,
                    "package: name='%s' versionCode='42' versionName='0.9.0'" % package]):
                with self.assertRaises(ValueError):
                    p.identity('fixture')

    def test_bytes(self):
        old = b'old'
        new = b'new'
        digest = p.hashlib.sha256(new).hexdigest()
        baseline = p.json.dumps([dict(version='0.8.9.4',sha256=p.hashlib.sha256(old).hexdigest())])
        for code,version,data,ok in [(43,'0.9.0',new,True),(44,'1.0',new,True),
                                     (42,'0.9.0',new,False),(43,'0.8.8',new,False),
                                     (43,'0.9.0',b'other',False)]:
            with patch.object(p.Path,'read_text',return_value=baseline), patch.object(
                    p.Path,'read_bytes',side_effect=[old,data,data]), patch.object(
                    p,'identity',side_effect=[(42,'0.8.9.4'),(code,version)]):
                if ok:
                    p.candidate('old','new',digest,version,p.json.loads(baseline)[0])
                else:
                    with self.assertRaises(ValueError):
                        p.candidate('old','new',digest,version,p.json.loads(baseline)[0])


if __name__ == '__main__':
    unittest.main()
