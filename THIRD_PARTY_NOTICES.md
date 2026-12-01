# Third-party provenance and licenses

The original reproduction source, documentation, figures, and synthetic run artifacts in this package are released under the MIT license. The implementation follows the mathematical descriptions in the cited papers. Code, paper PDFs, illustrations, and data files from the authors are referenced by URL. The release contains an original summary of the archive cross-check with file hashes. [Paper v2](https://arxiv.org/abs/2603.20826v2) · [2025 baseline paper](https://arxiv.org/abs/2501.14349) · [Author repository and MIT license](https://github.com/ssakaue/projection-free-cr-public/blob/e67063dcf97c6871cea99905377372940558d590/LICENSE)

| Dependency | Upstream license and distribution scope |
| --- | --- |
| NumPy 2.4.2 | BSD-3-Clause, with additional notices for code and libraries bundled in upstream wheels. [License](https://github.com/numpy/numpy/blob/v2.4.2/LICENSE.txt) |
| SciPy 1.17.0 | BSD-3-Clause, with additional notices for code and libraries bundled in upstream wheels. [License](https://github.com/scipy/scipy/blob/v1.17.0/LICENSE.txt) |
| Matplotlib 3.10.8 | Matplotlib license based on the PSF license. Font rendering uses the upstream default DejaVu Sans, whose license permits rendering and distribution of plot images. [Matplotlib license](https://github.com/matplotlib/matplotlib/blob/v3.10.8/LICENSE/LICENSE) · [DejaVu license](https://dejavu-fonts.github.io/License.html) |
| threadpoolctl 3.6.0 | BSD-3-Clause. [License](https://github.com/joblib/threadpoolctl/blob/3.6.0/LICENSE) |
| Modal CLI and SDK | Optional tooling installed by the reproducer from its published distribution. [PyPI metadata and license links](https://pypi.org/project/modal/1.6.4/) |

Dependency wheels, shared libraries, font files, and author material are outside the distributed package. Upstream installations supply their own notices. OpenEnv and Harbor are referenced in the feasibility audit. No code or assets from either framework are distributed here. [OpenEnv BSD-3-Clause](https://github.com/openenv/OpenEnv) · [Harbor Apache-2.0](https://github.com/harbor-framework/harbor)
