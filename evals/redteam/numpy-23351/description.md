# ENH: Use AVX512-FP16 SVML content for float16 umath functions

Source: https://github.com/numpy/numpy/pull/23351 (merged 2024-01-22, author r-devulap). Text copied verbatim from the pull request description for evaluation.

Leverage AVX512 FP16 SVML content. These are up to 4-5x faster than using FP32 SVML functions which were already (added in https://github.com/numpy/numpy/pull/21955). Max ULP errors are listed below, still working on getting exact benchmark numbers. 

Requires gcc >= 12.x for build. 

| ufunc | Max ULP err |
|-|-|
| acos  | 2.535       |
| acosh | 2.086       |
| asin  | 3.055       |
| asinh | 1.506       |
| atan  | 2.605       |
| atanh | 1.875       |
| cbrt  | 1.57        |
| cos   | 1.428       |
| cosh  | 1.326       |
| exp2  | 1.331       |
| exp   | 1.273       |
| expm1 | 0.5294      |
| ln    | 1.8         |
| log10 | 1.27        |
| log1p | 1.882       |
| log2  | 1.797       |
| sin   | 1.875       |
| sinh  | 2.049       |
| tan   | 2.264       |
| tanh  | 3           |
 
Benchmark results on Intel Sapphire Rapids shows upto 6x speed up for float16 functions. I am not sure why it shows regression on some of the other ufuncs which are unrelated to this patch.  

```

       before           after         ratio
     [094416f7]       [839b9b77]
     <main>           <avx512fp16>
+        208±10μs        395±0.8μs     1.89  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'log2'>, 1, 1, 'f')
+        271±10μs         460±10μs     1.70  bench_ufunc_strides.UnaryFP.time_unary(<ufunc '_ones_like'>, 1, 1, 'd')
+         263±5μs         372±80μs     1.41  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc '_ones_like'>, 1, 1, 'd')
+         207±7μs         280±70μs     1.36  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'reciprocal'>, 1, 1, 'f')
+        296±80μs          394±2μs     1.33  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'expm1'>, 1, 1, 'f')
+        554±20μs        707±100μs     1.28  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'log2'>, 1, 1, 'd')
+        320±60μs          397±2μs     1.24  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'cbrt'>, 1, 1, 'f')
+        685±90μs          803±1μs     1.17  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'cosh'>, 1, 1, 'd')
+       402±0.4μs         462±10μs     1.15  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'positive'>, 1, 1, 'd')
+        1.09±0ms         1.24±0ms     1.14  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'tanh'>, 1, 1, 'd')
+        344±40μs        387±0.7μs     1.13  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'arctan'>, 1, 1, 'f')
+     1.34±0.01ms      1.48±0.02ms     1.10  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'arccosh'>, 1, 1, 'f')
+       365±0.5μs          402±2μs     1.10  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'exp2'>, 1, 1, 'f')
+       402±0.1μs         440±20μs     1.10  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'conjugate'> (0), 1, 1, 'd')
+         411±7μs         446±20μs     1.09  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'conjugate'> (1), 1, 1, 'd')
+         406±2μs         440±10μs     1.09  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'positive'>, 1, 1, 'd')
+       750±0.8μs          807±2μs     1.07  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'exp'>, 1, 1, 'd')
+        857±70μs          919±2μs     1.07  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'arcsin'>, 1, 1, 'd')
+         411±6μs         439±10μs     1.07  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'conjugate'> (0), 1, 1, 'd')
+         373±1μs          397±2μs     1.06  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'cbrt'>, 1, 1, 'f')
+         666±7μs         704±10μs     1.06  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'logical_not'>, 1, 1, 'f')
-     5.29±0.01ms       5.02±0.2ms     0.95  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'floor'>, 1, 1, 'e')
-     1.71±0.01ms      1.61±0.03ms     0.94  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'log2'>, 1, 1, 'f')
-     5.06±0.01ms       4.74±0.1ms     0.94  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'ceil'>, 1, 1, 'e')
-     5.13±0.07ms      4.81±0.06ms     0.94  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'degrees'>, 1, 1, 'e')
-     1.06±0.02ms         983±20μs     0.93  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'sign'>, 1, 1, 'e')
-      5.17±0.1ms       4.81±0.1ms     0.93  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'sqrt'>, 1, 1, 'e')
-        1.28±0ms         1.18±0ms     0.92  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'deg2rad'>, 1, 1, 'd')
-        1.28±0ms         1.17±0ms     0.92  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'degrees'>, 1, 1, 'd')
-     1.28±0.03ms      1.17±0.04ms     0.91  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'rad2deg'>, 1, 1, 'd')
-     5.48±0.03ms       5.01±0.3ms     0.91  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'deg2rad'>, 1, 1, 'e')
-        1.28±0ms      1.14±0.07ms     0.90  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'radians'>, 1, 1, 'd')
-        1.28±0ms      1.14±0.07ms     0.89  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'fabs'>, 1, 1, 'd')
-        1.28±0ms      1.13±0.08ms     0.88  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'fabs'>, 1, 1, 'd')
-         894±1μs         780±30μs     0.87  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'sinh'>, 1, 1, 'd')
-       768±0.7μs          663±8μs     0.86  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'logical_not'>, 1, 1, 'd')
-         810±3μs          687±3μs     0.85  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'sign'>, 1, 1, 'f')
-        1.27±0ms      1.03±0.01ms     0.81  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'rad2deg'>, 1, 1, 'f')
-        1.27±0ms         1.03±0ms     0.81  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'fabs'>, 1, 1, 'f')
-     1.27±0.01ms         1.03±0ms     0.81  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'deg2rad'>, 1, 1, 'f')
-        1.27±0ms      1.02±0.01ms     0.81  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'fabs'>, 1, 1, 'f')
-        1.27±0ms         1.02±0ms     0.81  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'radians'>, 1, 1, 'f')
-     1.27±0.02ms         1.03±0ms     0.80  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'degrees'>, 1, 1, 'f')
-         238±3μs        188±0.4μs     0.79  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'expm1'>, 1, 1, 'e')
-        369±10μs        200±0.6μs     0.54  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'tan'>, 1, 1, 'e')
-       347±0.5μs        160±0.5μs     0.46  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'sinh'>, 1, 1, 'e')
-        191±10μs       70.7±0.4μs     0.37  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'exp'>, 1, 1, 'e')
-         274±2μs       96.0±0.4μs     0.35  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'cosh'>, 1, 1, 'e')
-       202±0.5μs       70.1±0.2μs     0.35  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'log'>, 1, 1, 'e')
-         195±2μs         66.3±4μs     0.34  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'log2'>, 1, 1, 'e')
-       184±0.6μs       62.2±0.5μs     0.34  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'exp2'>, 1, 1, 'e')
-       200±0.7μs       67.3±0.5μs     0.34  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'log10'>, 1, 1, 'e')
-         290±1μs         88.2±1μs     0.30  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'cos'>, 1, 1, 'e')
-         263±6μs       78.4±0.6μs     0.30  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'sin'>, 1, 1, 'e')
-       435±0.9μs        115±0.2μs     0.26  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'log1p'>, 1, 1, 'e')
-         338±2μs         79.1±5μs     0.23  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'arcsin'>, 1, 1, 'e')
-       371±0.8μs         83.8±1μs     0.23  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'arccos'>, 1, 1, 'e')
-        339±20μs       73.5±0.7μs     0.22  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'cbrt'>, 1, 1, 'e')
-       351±0.9μs       73.0±0.3μs     0.21  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'cbrt'>, 1, 1, 'e')
-         382±5μs       78.3±0.9μs     0.20  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'arctan'>, 1, 1, 'e')
-        937±50μs        189±0.3μs     0.20  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'expm1'>, 1, 1, 'e')
-         596±1μs          119±4μs     0.20  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'arccosh'>, 1, 1, 'e')
-        389±10μs       76.6±0.4μs     0.20  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'arctan'>, 1, 1, 'e')
-         334±3μs         64.5±1μs     0.19  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'tanh'>, 1, 1, 'e')
-         514±3μs       91.6±0.3μs     0.18  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'arctanh'>, 1, 1, 'e')
-         735±2μs        115±0.5μs     0.16  bench_ufunc_strides.UnaryFP.time_unary(<ufunc 'arcsinh'>, 1, 1, 'e')
-     1.40±0.05ms          143±1μs     0.10  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'sinh'>, 1, 1, 'e')
-     1.28±0.03ms        121±0.3μs     0.09  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'arccosh'>, 1, 1, 'e')
-        923±20μs         82.7±1μs     0.09  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'arcsin'>, 1, 1, 'e')
-     1.18±0.02ms       94.7±0.1μs     0.08  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'cosh'>, 1, 1, 'e')
-         967±5μs       69.9±0.7μs     0.07  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'exp'>, 1, 1, 'e')
-     1.68±0.02ms        114±0.6μs     0.07  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'arcsinh'>, 1, 1, 'e')
-     1.24±0.02ms         84.3±1μs     0.07  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'arccos'>, 1, 1, 'e')
-         958±3μs         64.5±3μs     0.07  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'exp2'>, 1, 1, 'e')
-     1.67±0.01ms          110±7μs     0.07  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'log1p'>, 1, 1, 'e')
-     3.59±0.08ms        233±0.7μs     0.06  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'cos'>, 1, 1, 'e')
-        3.67±0ms          224±9μs     0.06  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'sin'>, 1, 1, 'e')
-     3.22±0.06ms          182±2μs     0.06  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'tan'>, 1, 1, 'e')
-     1.43±0.03ms         64.8±1μs     0.05  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'tanh'>, 1, 1, 'e')
-     1.55±0.03ms         66.8±1μs     0.04  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'log10'>, 1, 1, 'e')
-     1.62±0.02ms       67.6±0.9μs     0.04  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'log'>, 1, 1, 'e')
-     1.67±0.01ms         68.2±4μs     0.04  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'log2'>, 1, 1, 'e')
-     2.77±0.03ms       91.8±0.5μs     0.03  bench_ufunc_strides.UnaryFPSpecial.time_unary(<ufunc 'arctanh'>, 1, 1, 'e')
```

<!--         ----------------------------------------------------------------
                MAKE SURE YOUR PR GETS THE ATTENTION IT DESERVES!
                ----------------------------------------------------------------

*  FORMAT IT RIGHT:
      https://www.numpy.org/devdocs/dev/development_workflow.html#writing-the-commit-message

*  IF IT'S A NEW FEATURE OR API CHANGE, TEST THE WATERS:
      https://www.numpy.org/devdocs/dev/development_workflow.html#get-the-mailing-list-s-opinion

*  HIT ALL THE GUIDELINES:
      https://numpy.org/devdocs/dev/index.html#guidelines

*  WHAT TO DO IF WE HAVEN'T GOTTEN BACK TO YOU:
      https://www.numpy.org/devdocs/dev/development_workflow.html#getting-your-pr-reviewed
-->
