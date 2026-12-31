# Reference environment for the earlier comparison runs

This package inventory comes from the **10% margin reference runs**. It documents the two software environments that preceded the final experiments. For installation, follow the [quick start](../README.md#quick-start).

| Environment | Packages |
| --- | --- |
| CPU solver container | Python 3.11.14, NumPy 1.25.2, SciPy 1.11.2, mpi4py 3.1.6, petsc4py 3.18.5 |
| Coupling and geometry in the container | OpenMDAO 3.37.0, MPhys 2.0.0, pyGeo 1.17.1, IDWarp 2.6.4 |
| Solvers and transfer in the container | ADflow 2.13.1, TACS 3.10.1, FUNtoFEM 0.3.10 |
| GPU model process on the host | Python 3.12.9, PyTorch 2.11.0+cu128 (CUDA 12.8), NumPy 2.5.3, SciPy 1.18.1 |

Both [paper cases](../README.md#experiment-environment) use a **12% strength margin**. The final logs identify the solver configuration and selected versions, but they do not independently enumerate the whole environment. The Python demos use the dependencies in [requirements.txt](../requirements.txt).
