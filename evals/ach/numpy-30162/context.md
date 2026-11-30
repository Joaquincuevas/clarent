# TST: a flaky test on macOS arm64 (RuntimeWarning: invalid value encountered in matmul)

Source: https://github.com/numpy/numpy/issues/30162 (opened 2025-11-06T09:26:48Z). Everything below is copied verbatim from the thread, up to 2025-11-18T15:56:59Z (exclusive).

## Issue body

Seen in gh-30160
@mattip reported seeing this independently too

Basically, the test (sometimes) fails as
```
FAILED numpy/linalg/tests/test_linalg.py::TestQR::test_stacked_inputs[float32-outer_size2-size1] - RuntimeWarning: invalid value encountered in matmul
```

I'm able to reproduce this locally (although unreliably), so I'll attempt a bisection.
possibly related to gh-29820

## Comment 1 — 2025-11-06T09:36:19Z — https://github.com/numpy/numpy/issues/30162#issuecomment-3496170375

Hum, looks like I was insanely lucky when I reproduced it locally after only ~5 attempts. I was not yet able to hit the bug (which I assume is a race) a single time since, despite dozens of subsequent attempts. Would be great to know if there's anything I can do to increase the likelyhood of hitting the race.

## Comment 2 — 2025-11-06T09:45:23Z — https://github.com/numpy/numpy/issues/30162#issuecomment-3496214608

Ah, got it a second time. I tried both Python 3.11 and 3.14 and I think both my lucky tries were on 3.11.

here's the script I'm running
```sh
set -euxo pipefail

uv venv -c -p 3.11
source .venv/bin/activate

uv pip install -r requirements/build_requirements.txt -r requirements/test_requirements.txt
spin build --clean
spin test -j2 -- numpy/linalg --timeout=30
```

(I'm building from scratch every time because I have no idea if this bug may be affected (possibly hidden) by partial rebuilds)

## Comment 3 — 2025-11-06T09:50:03Z — https://github.com/numpy/numpy/issues/30162#issuecomment-3496241119

Documenting the failure:
<details><summary>CI run failure</summary>

```
$ /Library/Frameworks/Python.framework/Versions/3.11/bin/python -P -m pytest -n 2 -m 'not slow' numpy/linalg --timeout=600 --durations=10
============================= test session starts ==============================
platform darwin -- Python 3.11.9, pytest-7.4.0, pluggy-1.6.0
rootdir: /Users/runner/work/numpy/numpy
configfile: pytest.ini
plugins: xdist-3.8.0, timeout-2.4.0, cov-4.1.0, hypothesis-6.142.2
timeout: 600.0s
timeout method: signal
timeout func_only: False
created: 2/2 workers
2 workers [459 items]

..................................x..................................... [ 15%]
........................................................................ [ 31%]
......................................................................... [ 47%]
........................................................................ [ 62%]
....................................................................F.... [ 78%]
.........................................................s...........s.. [ 94%]
.....................x...                                                [100%]
=================================== FAILURES ===================================
____________ TestQR.test_stacked_inputs[float32-outer_size2-size1] _____________
[gw1] darwin -- Python 3.11.9 /Library/Frameworks/Python.framework/Versions/3.11/bin/python

self = <numpy.linalg.tests.test_linalg.TestQR object at 0x106b9abd0>
outer_size = (2, 3, 4), size = (4, 3), dt = <class 'numpy.float32'>

    @pytest.mark.parametrize("size", [
        (3, 4), (4, 3), (4, 4),
        (3, 0), (0, 3)])
    @pytest.mark.parametrize("outer_size", [
        (2, 2), (2,), (2, 3, 4)])
    @pytest.mark.parametrize("dt", [
        np.single, np.double,
        np.csingle, np.cdouble])
    def test_stacked_inputs(self, outer_size, size, dt):
    
        rng = np.random.default_rng(123)
        A = rng.normal(size=outer_size + size).astype(dt)
        B = rng.normal(size=outer_size + size).astype(dt)
>       self.check_qr_stacked(A)

A          = array([[[[[-0.9891214 , -0.36778665,  1.2879252 ],
          [ 0.19397442,  0.9202309 ,  0.5771038 ],
          [-0.63...         [-0.38024592, -1.7452345 , -0.07476547],
          [-0.6747657 , -1.7015473 ,  0.31218666]]]]], dtype=float32)
B          = array([[[[[-1.05055904e+00,  7.18370795e-01, -8.97489429e-01],
          [ 9.77046371e-01,  4.25423503e-01,  1.0860990...72074080e-01, -1.03079081e+00],
          [-8.12349617e-01,  1.14889920e+00,  1.33000448e-01]]]]],
      dtype=float32)
dt         = <class 'numpy.float32'>
outer_size = (2, 3, 4)
rng        = Generator(PCG64) at 0x106BF4200
self       = <numpy.linalg.tests.test_linalg.TestQR object at 0x106b9abd0>
size       = (4, 3)

numpy/linalg/tests/test_linalg.py:1862: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <numpy.linalg.tests.test_linalg.TestQR object at 0x106b9abd0>
a = array([[[[[-0.9891214 , -0.36778665,  1.2879252 ],
          [ 0.19397442,  0.9202309 ,  0.5771038 ],
          [-0.63...         [-0.38024592, -1.7452345 , -0.07476547],
          [-0.6747657 , -1.7015473 ,  0.31218666]]]]], dtype=float32)

    def check_qr_stacked(self, a):
        # This test expects the argument `a` to be an ndarray or
        # a subclass of an ndarray of inexact type.
        a_type = type(a)
        a_dtype = a.dtype
        m, n = a.shape[-2:]
        k = min(m, n)
    
        # mode == 'complete'
        q, r = linalg.qr(a, mode='complete')
        assert_(q.dtype == a_dtype)
        assert_(r.dtype == a_dtype)
        assert_(isinstance(q, a_type))
        assert_(isinstance(r, a_type))
        assert_(q.shape[-2:] == (m, m))
        assert_(r.shape[-2:] == (m, n))
        assert_almost_equal(matmul(q, r), a)
        I_mat = np.identity(q.shape[-1])
        stack_I_mat = np.broadcast_to(I_mat,
                        q.shape[:-2] + (q.shape[-1],) * 2)
>       assert_almost_equal

[... cut by evals/fetch.py ...]

## Comment 4 — 2025-11-06T09:51:38Z — https://github.com/numpy/numpy/issues/30162#issuecomment-3496247782

and for reference I'm running macos 15.7.1

I'm going to try and loop over my reprod script, see if I can reliably get a failure in a reasonable amount of time.

## Comment 5 — 2025-11-09T06:30:03Z — https://github.com/numpy/numpy/issues/30162#issuecomment-3507573201

@neutrinoceros do you have a M4 mac? We added code to ignore FPEs when Acclerate uses SME, but this seems to be something else. @Developer-Ecosystem-Engineering could you take a look?

## Comment 6 — 2025-11-09T06:55:27Z — https://github.com/numpy/numpy/issues/30162#issuecomment-3507585399

My mac is an M2. Is it expected to make a difference ?

## Comment 7 — 2025-11-17T09:32:40Z — https://github.com/numpy/numpy/issues/30162#issuecomment-3540791468

with gh-29820 being resolved, I retried this on the latest state of `main`, and I can still reproduce the error.
