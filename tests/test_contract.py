"""Offline state transitions. The VM and network are exercised separately on Studionet."""
import json
import unittest
from types import SimpleNamespace
from pathlib import Path

class Return:
    def __init__(self, value):
        self.calldata = value


def consensus(observe, validator):
    value = observe()
    assert not validator(Return('[]'))
    assert validator(Return(value))
    return value


def load(name):
    public = SimpleNamespace(view=lambda f:f, write=lambda f:f)
    gl = SimpleNamespace(Contract=object, public=public, message=SimpleNamespace(sender_address='A'),
                         vm=SimpleNamespace(Return=Return, run_nondet_unsafe=consensus))
    scope = dict(gl=gl, TreeMap=dict, u256=int)
    src = Path('contracts',name+'.py').read_text().replace('from genlayer import *','')
    exec(src,scope)
    return gl,scope


class Palette(unittest.TestCase):
    def setUp(self):
        _, self.env = load('chromapact')
        self.inks=['#000000','#ffffff']
        def fetch(url):
            i=int(url.endswith('dark.json'))
            return {'fg':{'default':self.inks[i]},'canvas':{'default':['#ffffff','#000000'][i]}}
        self.env['fetch']=fetch
        self.c=self.env['ChromaPact']()
        self.c.records={}

    def test_retire(self):
        self.c.issue('fg.default','canvas.default',70000)
        self.assertIn('--ink:#ffffff',self.c.css('1'))
        self.c.recheck('1')
        self.inks[1]='#fefefe'
        self.c.recheck('1')
        self.assertEqual(json.loads(self.c.inspect('1'))['status'],'STALE')
        with self.assertRaisesRegex(ValueError,'NOT_ACTIVE'):
            self.c.css('1')

    def test_one_failure_blocks(self):
        self.inks[0]='#777777'
        self.c.issue('fg.default','canvas.default',45000)
        self.assertEqual(json.loads(self.c.inspect('1'))['status'],'HELD')
        with self.assertRaisesRegex(ValueError,'NOT_ACTIVE'):
            self.c.recheck('1')

    def test_threshold(self):
        ratio=self.env['ratio']
        self.assertEqual(ratio('#ffffff','#000000'),210000)
        self.assertLess(ratio('#777777','#ffffff'),45000)
        self.assertGreater(ratio('#767676','#ffffff'),45000)
        with self.assertRaises(ValueError):
            ratio('#12345678','#000000')
