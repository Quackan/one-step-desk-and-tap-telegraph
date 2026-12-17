import unittest
import cv2 as cv
import numpy as np
from scan import screen

def encode(x):
    ok,b=cv.imencode('.png',x)
    assert ok
    return b.tobytes()

class Tests(unittest.TestCase):
    def test_unreadable(self):
        with self.assertRaises(ValueError):screen(b'no image here')
    def test_blank(self):
        self.assertFalse(screen(encode(np.zeros((200,200),np.uint8)))['review'])
    def test_patch(self):
        x=np.random.default_rng(8101).integers(0,256,(450,640),dtype=np.uint8)
        self.assertFalse(screen(encode(x))['review'])
        x[180:380,350:550]=x[20:220,10:210]
        y=screen(encode(x))
        self.assertTrue(y['review'])
        self.assertGreaterEqual(sum(abs(abs(a[0]-b[0])-340)<=3 for a,b in y['links']),5)
if __name__=='__main__':unittest.main()
