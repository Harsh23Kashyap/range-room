# Range Room findings

The registered comparison does not show a substantial image-quality benefit from moving the range constraint inside the solver. Mean MSE is lower by 1.87211457283e-07, or 0.032597% relative to clipping afterward. Box-inside wins 41/48 cases and loses 7/48. No generalization p-value or CI is claimed from two source photographs.

Mean MSE: unbounded DR 0.000574389299845; post-clipped DR 0.000574329291453; box-inside DR 0.000574142079996; independent CP 0.000579552146617. These are matched 500-iteration results, not optimal-solution or runtime superiority claims. Sourceparameter transfer and convergence differences remain limitations.

The 48 cases use two pinned CC0 photographs, four corner128×128 crops each, three synthetic impulse densities and two fixed seeds. They produce144 solver fits. Kernels and noise are authored; this is not real-camera blur, blind deblurring, EFF/curvelet reproduction or a native MATLAB figure reproduction.

The useful distinction is between the optimization objective and clean-image quality. The source already permits pixel bounds, and clipping afterward is a strong ordinary control that cannot increase squared error when the clean image lies in [0,1]. This known fact and the box constraint are not new algorithms.

All final arrays, source crops, 48-case coverage, MSE, PSNR, overshoot and objectives passed an independent direct-spatial checker. Maximum objective discrepancy 2.2737367544323206e-13; metric discrepancy 0. This does not prove convergence. Native MATLAB/Octave was unavailable. The paper's full 15 pages, all 7 figures and 1,063 MATLAB lines were read before the prospective comparison. First complete outputs were committed before analysis.

Per-image and per-noise values are in analysis.json. Camera mean MSE difference 3.5906446681132346e-7; Chelsea 1.5358447754534297e-8. No crops, parameters or cases were removed after inspection. Images use a fixed [0,1] display range; unbounded float results are retained even though displayPNGvalues are clipped.

Sources: Daniel O'Connor and Lieven Vandenberghe, Total variation image deblurring with space-varying kernel, Computational Optimization and Applications67,521–541,2017. Author preprint https://www.seas.ucla.edu/~vandenbe/publications/spacevariant.pdf . Camera photograph Lav Varshney CC0; Chelsea Stefan van der Walt CC0; pinned scikit-image data provenance in data/SOURCES.json.
