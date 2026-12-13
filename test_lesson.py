import io
import json
import unittest
from types import SimpleNamespace
from uuid import uuid4
from storage import LessonStore
from unittest.mock import patch
from lesson import Lesson, Problem
from server import Handler


def request(view, action):
    return {**{k:view[k] for k in ('revision','session_id','task_id','snapshot_id')},
            'event_id':str(uuid4()),'event':action}


def rule(part='tp',pool=('tp','fp')):
    return dict(type='commit',part=[part],pool=list(pool))


class Teaching(unittest.TestCase):
    def setUp(self):
        self.s = Lesson()
        self.assertNotIn('counts',self.s.public())
        self.send('run',value='99%')

    def send(self,kind=None,**args):
        return self.s.apply(request(self.s.public(),args if kind is None else dict(type=kind,**args)))

    def test_trap(self):
        self.send(**rule('fp'))
        self.assertEqual(self.s.attempts[-1]['criteria'],dict(pool=True,overlap=False))
        self.assertEqual(self.send('confirm')['counts']['fp'],99)
        v=self.send('change',value='50%')
        self.assertEqual(v['counts']['fp'],198)
        self.assertIn('1/3',v['result'])
        self.assertEqual(v['rule']['part'],['fp'])

    def test_arithmetic(self):
        v=self.send(**rule())
        self.assertFalse(v['result'])
        self.assertIn('groups are right',self.send('answer',value='99%')['turn'])
        self.assertEqual(self.send('answer',value='99/198')['phase'],'review')
        self.assertEqual(self.s.attempts[-2]['help_before'],0)

    def test_prevalence_reset_and_prediction(self):
        self.send(**rule('fp'))
        self.send('confirm')
        self.send('change',value='50%')
        before=self.send('start_prior')
        self.assertEqual(before['rate'],1)
        self.assertEqual(before['counts']['fp'],99)
        self.assertFalse(before['result'])
        with self.assertRaises(Problem):
            self.send('set_prior',value=10)
        after=self.send('predict_prior',value='50%')
        self.assertEqual(after['result'],'990 / 1080 = 11/12')
        self.assertIn('kept the share fixed',after['turn'])
        self.assertEqual(after['before'],before['counts'])
        n=len(self.s.attempts)
        for rate in [5,2,1,10]:
            v=self.send('set_prior',value=rate)
            self.assertEqual(v['counts']['tp'],99*rate)
            self.assertEqual(v['counts']['fp'],100-rate)
            self.assertEqual(sum(v['counts'].values()),10000)
        self.assertEqual(len(self.s.attempts),n)
        for value in [True, 0, 7, '5']:
            with self.assertRaises(Problem):
                self.send('set_prior',value=value)
        self.assertEqual(self.send('new')['prevalence'],1)

    def test_probe_limit(self):
        for i in range(2):
            self.assertIn('every fraud',self.send(**rule(pool=('tp','fn')))['turn'])
        self.assertEqual(self.send(**rule(pool=('tp','fn')))['phase'],'review')
        self.assertEqual(self.s.probes,2)

    def test_skip_probe(self):
        self.send(**rule())
        self.assertFalse(self.send('answer',value='50%')['assisted'])

    def test_dispute(self):
        self.send(**rule('fp'))
        self.send('revise')
        self.send(**rule())
        self.assertEqual(self.s.attempts[-2]['kind'],'dispute')
        self.assertEqual(self.s.attempts[-3]['value']['part'],['fp'])

    def test_invalid(self):
        self.send(**rule())
        rev=self.s.revision
        for x in ['50','1/0','2+2','1e9','NaN',None,'1234567890123']:
            with self.assertRaises(Problem):
                self.send('answer',value=x)
        self.assertEqual(self.s.revision,rev)

    def test_stale(self):
        for k in ['revision','task_id','session_id','snapshot_id']:
            with self.assertRaises(Problem):
                self.s.apply({**request(self.s.public(),rule()),k:'old'})
        self.assertEqual(self.s.revision,1)

    def test_retry(self):
        a=request(self.s.public(),rule())
        old=self.s.apply(a)
        self.send('help')
        self.assertEqual(self.s.apply(a),old)
        with self.assertRaises(Problem):
            self.s.apply(dict(a,event=rule('fp')))
        self.assertEqual(len(self.s.attempts),2)


class Wire(unittest.TestCase):
    def test_http(self):
        server=SimpleNamespace(host='127.0.0.1:8765',store=LessonStore())
        self.addCleanup(server.store.close)
        def query(path,body=None,cookie='',origin='http://127.0.0.1:8765'):
            raw=json.dumps(body).encode() if body else b''
            head=(f"{'POST' if body else 'GET'} {path} HTTP/1.0\r\nHost: {server.host}\r\n"
                  f"Origin: {origin}\r\nCookie: {cookie}\r\nContent-Type: application/json\r\n"
                  f"Content-Length: {len(raw)}\r\n\r\n").encode()
            out=io.BytesIO()
            conn=SimpleNamespace(settimeout=lambda t:None,makefile=lambda *a:io.BytesIO(head+raw),sendall=out.write)
            with patch.object(Handler,'log_message'):
                Handler(conn,('127.0.0.1',1),server)
            return out.getvalue().split(b'\r\n\r\n',1)
        for url in ['/lesson','/style.css','/app.js']:
            self.assertIn(b'200 OK',query(url)[0])
        h,b=query('/api/session')
        cookie=h.split(b'Set-Cookie: ')[1].split(b';')[0].decode()
        _,b=query('/api/turns',request(json.loads(b),dict(type='topic',value='detector')),cookie)
        move=request(json.loads(b),dict(type='run',value=''))
        self.assertIn(b'404',query('/api/turns',move)[0])
        self.assertIn(b'403',query('/api/turns',move,cookie,'https://example.org')[0])
        h,b=query('/api/turns',move,cookie)
        self.assertEqual(json.loads(b)['counts']['fp'],99)
        self.assertEqual(query('/api/session',cookie=cookie)[1],b)


if __name__=='__main__':
    unittest.main()
