# Range Room

An image-comparison desk and controlled extension of O'Connor and Vandenberghe's spatially varying Huber/TV deblurring work.

The 48-case comparison finds only 0.032597% lower mean pixel MSE from in-solver boxing versus clipping afterward, with seven losses. This is not evidence of a useful general gain. The paper already supports bounds; no new solver is claimed.

## Reproduce

Use Python 3.12 and install requirements.txt. Run `python preflight.py`, `python check.py`, and `python check_projection.py`. Run `python study.py --out repeat`, then `python check_repeat.py` for a fresh 144-fit reconstruction. Timing values are descriptive and excluded from equality checks. Serve site/ with a static HTTP server.

The final float reconstructions, observations, clean crops and full objective histories are saved under results/. Intermediate iteration snapshots are omitted from this public snapshot to reduce size; they are not needed for the final-array validation. A fresh run also produces those snapshots. All final numerical arrays match the retained first local run. The private source PDF, unlicensed MATLAB archive, Barbara and motorcycle assets are not redistributed.

## Scope and credits

This is an independent Python implementation of the paper's Nagy–O'Leary formulation, not native MATLAB execution or source figure replication. All 15 paper pages, seven figures and 1,063 released MATLAB lines were read. Different images, random streams and conservative CP norm bound are explicit. Fixed parameters and 500 iterations do not prove convergence or runtime superiority.

Camera photograph: Lav Varshney, CC0. Chelsea photograph: Stefan van der Walt, CC0. Pinned scikit-image commit, URLs and hashes are in data/SOURCES.json. Derived PNGs use one fixed [0,1] display range; raw out-of-range estimates remain saved.

Paper: Daniel O'Connor and Lieven Vandenberghe, Total variation image deblurring with space-varying kernel, Computational Optimization and Applications 67, 521–541, 2017. Author preprint: https://www.seas.ucla.edu/~vandenbe/publications/spacevariant.pdf .
