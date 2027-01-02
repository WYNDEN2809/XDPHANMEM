import hashlib
import io
import sys
import unittest
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src/prepare'))
from stage_candidates import verify_original

class CandidateTests(unittest.TestCase):
    def setUp(self):
        buf=io.BytesIO()
        Image.new('RGB',(12,16)).save(buf,format='JPEG')
        self.data=buf.getvalue()
        self.row={'bytes':len(self.data),'sha1':hashlib.sha1(self.data).hexdigest(),'size':[12,16]}

    def test_valid_original(self):
        verify_original(self.data,self.row)

    def test_wrong_hash(self):
        with self.assertRaises(ValueError):
            verify_original(self.data,dict(self.row,sha1='0'*40))

    def test_wrong_dimensions(self):
        with self.assertRaises(ValueError):
            verify_original(self.data,dict(self.row,size=[16,12]))

    def test_truncated(self):
        with self.assertRaises(ValueError):
            verify_original(self.data[:-1],self.row)
