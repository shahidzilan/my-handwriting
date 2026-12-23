"""python test.py  -> quick check that rendering works"""
import numpy as np, write

pages = write.render('The quick brown fox jumps over the lazy dog. 0123456789\n'*3)
assert len(pages) == 1 and pages[0].size == (write.W, write.H)
assert np.asarray(pages[0]).min() < 80, 'page is blank'
assert len(write.render('hello\n'*60)) > 1, 'long text should start a new page'
try:
    write.render('a * b')
except SystemExit as e:
    assert '*' in str(e)
else:
    raise AssertionError('unsupported characters must be reported, not dropped')
print('ok')
