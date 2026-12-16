# Range constraints inside or after spatially varying deblurring

Prospective controlled-corruption study. Freeze before any reconstruction or aggregate inspection. This is an independent implementation of O'Connor and Vandenberghe's Nagy–O'Leary TV/Huber formulation, not native MATLAB reproduction or a new algorithm.

## Cases
Two pinned CC0 images camera and chelsea. Convert to grayscale with Pillow L, divide by255; no min/max contrast normalization. Take128×128 crops at each corner of each image, no resizing or subjective crop selection. Eight crop units. For each use impulse densities0,.03,.10 and RNGseeds101,202:48 cases, correlated within their two source photographs. Generate four17×17 normalized Gaussian kernels with sigma1,2,3,4 and source quadrant order top-left2,top-right1,bottom-left3,bottom-right4. Smooth quadrant indicators with17×17Gaussian sigma8 using replicate boundaries, normalize weights to sum1. Generate blur using replicate boundary convolution of clean crop, add Gaussian noise sigma.001, then independently replace pixels at chosen density with fair0/1. Clip noisy observed image to[0,1] consistently before solving; this is a declared implementation difference from MATLAB imnoise and RNG, not identical released noise.

## Matched methods
A: unbounded DR, source t900,beta.05,rho1.9,Huber mu.001,TV gamma.05,500iterations.
B: source-formulation DR with prox_f=projection[0,1] inside every iteration, otherwise identical500iterations.
C: clip A's final image to[0,1], no refit. This ordinary control cannot increase MSE when the truth is in[0,1]. It must be included in the primary comparison.
D: independent Chambolle–Pock unbounded solver, source tau.09,rho1.8,500iterations, using certified conservative squared operator-norm bound P+8=12 rather than the supplied Barbara-specific cached norm. Timing is descriptive, not a speed superiority claim. Keep objective error separate from reconstruction quality.

Boundary padding8 eachside; fidelity only original128×128; gradient periodic on144×144; final padding discarded. No source seed1/Barbara512/10kreference equality claim.

## Primary and secondary
Primary mean MSE(C)-MSE(B), equal weight each of48cases; positive favors in-solver box. Also report per-photograph, per-crop, per-noise values and counts wins/ties/losses at1e-12. No generalization p-value/CI from just two images. Secondary PSNR, overshoot fraction, original unbounded objective, and full original objective histories. Save raw float reconstructions before clipping toPNG display; PNGs fixed[0,1] display range, never per-image auto contrast. Report display clipping separately for unbounded methods. Ground truth used only evaluation, not tuning, early stopping or selecting reconstruction.

## Checks and stopping
Before collection: direct-vs-FFT convolution/adjoint, gradient adjoint, block linear solve on tiny dense operators, Huber prox first-order optimality and box feasibility. Independent checker recomputes objective with direct spatial convolution and roll gradients, all MSE/PSNR/overshoot and method coverage; compare sampled objective iterates and final arrays. Numerical tolerance1e-7 absolute for operator/objective check,1e-10 relative for metrics. Fresh repeat tolerance1e-10 for floatarrays, all case metadata exact. No refits or changes based on a disappointing primary outcome. Preserve any initial failures/amendments.

## Scope
Known nonblind spatial kernels; two photographs, eightcrops, syntheticnoise, fixedparameters, finiteiterations. Results may reflect convergence or sourceparametertransfer. No real-camerabenchmark, blinddeblurring, EFF/curvelet reproduction, or universal quality benefit. A useful application will compare image details, objective vs quality, constraints vs postprocessing, and export case-specific evidence.
