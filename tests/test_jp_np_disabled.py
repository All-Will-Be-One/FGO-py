"""Bounded JP NP status regression, extracted AST only: no device/kernel."""
import ast
import re
from pathlib import Path
from types import SimpleNamespace
import unittest

ROOT=Path(__file__).resolve().parents[1]
def frame(readings):
    tree=ast.parse((ROOT/'FGO-py/fgoDetect.py').read_text())
    jp=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='XDetectJP')
    names={'_jpActionDisabled','_jpNpActionDisabled','getActionDisabled','isHouguReady'}
    env=dict(re=re,numpy=SimpleNamespace(mean=lambda value:100))
    exec(compile(ast.Module(body=[n for n in jp.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),'jp_np_ast','exec'),env)
    class F:
        tmpl=SimpleNamespace(HOUGUSEALED=None)
        def _crop(self,rect):return rect
        def _compare(self,*args):return False
    for name in names:setattr(F,name,env[name])
    f=F()
    def ocr(rect,**kwargs):
        value=readings.get(rect,[])
        if isinstance(value,Exception):raise value
        return [SimpleNamespace(text=t,score=s)for t,s in value]
    f.ocr=SimpleNamespace(detect_and_ocr=ocr)
    return f

class JPNpDisabledTest(unittest.TestCase):
    legacy=(597,190,746,240)
    native=(570,155,765,218)
    def test_native_label_found_when_legacy_crop_empty(self):
        f=frame({self.native:[('行動不能',.996)]})
        self.assertEqual(f.getActionDisabled()['np'],[False,True,False])
        self.assertEqual(f.isHouguReady(f),[True,False,True])
    def test_legacy_positive_survives_native_negative(self):
        self.assertTrue(frame({self.legacy:[('行動不能',.99)]}).getActionDisabled()['np'][1])
    def test_partial_and_low_confidence_native_label_are_unknown(self):
        for text,score in [('乙行動不能',.867),('行動不能',.89),('行動不',.99),('不能',.9)]:
            f=frame({self.native:[(text,score)]})
            self.assertIsNone(f.getActionDisabled()['np'][1])
            self.assertFalse(f.isHouguReady(f)[1])
    def test_errors_and_invalid_confidence_are_unknown(self):
        for value in [RuntimeError('OCR unavailable'),[('行動不能',float('nan'))],[('Other',float('inf'))],[('Other',-1)]]:
            f=frame({self.native:value})
            self.assertIsNone(f.getActionDisabled()['np'][1])
            self.assertFalse(f.isHouguReady(f)[1])
    def test_positive_overrides_uncertain_other_strip(self):
        f=frame({self.native:[('行動不能',.99)],self.legacy:[('行動不',.7)]})
        self.assertTrue(f.getActionDisabled()['np'][1])
    def test_normal_np_and_unrelated_text_remain_available(self):
        for items in [[],[('勝利の剣',.99)], [('2nd Attack',.99)]]:
            f=frame({self.native:items})
            self.assertFalse(f.getActionDisabled()['np'][1])
            self.assertTrue(f.isHouguReady(f)[1])
    def test_sealed_np_remains_unavailable(self):
        f=frame({self.native:[('宝具封印',.99)]})
        f._compare=lambda *args:True
        self.assertEqual(f.isHouguReady(f),[False]*3)
    def test_three_slot_geometry_and_cached_single_frame(self):
        f=frame({(339,155,534,218):[('行動不能',.99)],(801,155,996,218):[('行動不能',.99)]})
        first=f.getActionDisabled()
        f.ocr.detect_and_ocr=lambda *args,**kwargs: (_ for _ in ()).throw(AssertionError('recapture'))
        self.assertIs(first,f.getActionDisabled())
        self.assertEqual(first['np'],[True,False,True])

if __name__=='__main__':unittest.main()
