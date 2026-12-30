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
        for path in ('app/logic/Score.java','weekly/Weekly.java','docs/notes/work.md'):
            f = files(path)
            self.assertEqual(self.check(f,jobs(f)), 'preview')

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
        f = files('weekly/Weekly.java')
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
        self.assertTrue({'clean-install','upgrade-0894','apk-identity','APP-001','APP-006'}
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
                    p.candidate('old','new',digest,version)
                else:
                    with self.assertRaises(ValueError):
                        p.candidate('old','new',digest,version)


if __name__ == '__main__':
    unittest.main()
