# Foundation Model-Based Aerostructural MDO

**Large-Scale Gradient-Based Aerostructural Optimization Using Pretrained Aerodynamic Foundation Models**

Hongyi Gao · Aoran Tian · Bingran Wang · The University of Sydney

[Quick start](#quick-start) · [Experiment environment](#experiment-environment) · [Wing demo](docs/wing_demo.md) · [Study data](examples/stw/) · [Validation](#what-happens-at-the-optimized-designs) · [Resources](#resources)

How can a model that predicts surface pressure and skin friction supply the loads **and derivatives** needed to optimize a flexible wing? Our study places a frozen aerodynamic foundation model between two differentiable mappings. The first maps the deformed wing to the model input. The second integrates predicted fields on that same deformed surface and distributes the loads to its vertices.

![The two aerodynamic components in a common design loop. The frozen model and its input and output mappings replace ADflow. Both variants exchange loads and displacements with TACS.](docs/images/overview.png)

This companion repository includes a **CPU demonstration**, selected tabulated results and scripts to check the reported comparisons. The production coupled solver, optimization inputs and raw simulation fields remain outside this release. The examples run without a GPU, model weights or a CFD installation.

The two paper cases use a **12% strength margin**. [`study.py`](study.py) derives the regional design bound from that margin and checks the table inputs before reporting results.

## Quick start

The public examples run on a CPU with **Python 3.10 or newer**. Use the following commands to check the timings, objective changes and constraints in Tables 2, 8 and 9. Both `study.py` and `compare.py` use only the Python standard library.

```sh
git clone https://github.com/RADO-Lab-USyd/foundation-model-based-aerostructural-mdo.git
cd foundation-model-based-aerostructural-mdo
python study.py
```

The wing demo needs NumPy ≥ 1.23. The plotting script needs Matplotlib ≥ 3.6. To install both in an isolated environment, run `python -m venv .venv` in the repository root. Activate it with `source .venv/bin/activate` in Bash or Zsh, or `.\.venv\Scripts\Activate.ps1` in Windows PowerShell.

```sh
python -m pip install -r requirements.txt
python wing_demo.py
python plot_limits.py
python -m unittest discover -s tests -v
```

The demo checks discrete virtual work and its derivatives. The plot command writes [the constraint comparison](docs/images/limits.png) to `local/limits.png`. Pass a path such as `local/limits.pdf` for a vector figure.

With Bash and the dependencies installed, run the table checks, Python wing demo and plot together with [`bash scripts/run_examples.sh`](scripts/run_examples.sh). Set `PYTHON` to select an interpreter. The Python examples were tested on Windows with Python 3.13.5, NumPy 2.6.0 and Matplotlib 3.11.2.

## How the two mappings work

A wing deformation changes both the predicted flow and the area and direction over which each force acts. The [six-node example](docs/wing_demo.md) separates these effects with an analytic pressure field on four triangles. It uses a small, synthetic mesh so that every matrix entry and derivative can be checked directly.

If $B$ averages vertex displacements at panel centroids, $B^T$ distributes panel forces to the vertices. For virtual displacements $D$ and panel forces $F$, the discrete work is identical on both sides.

$$
\langle BD, F\rangle_F = \langle D, B^T F\rangle_F
$$

Running `wing_demo.py` gives **2.478333333 J** on both sides. It checks the pressure and area-vector contributions to the derivative separately against central differences, then checks their sum.

The [C++17 example](cpp/wing_demo.cpp) performs the same calculation using a triangle loop and prints the loads at all six nodes. It needs only the C++ standard library. See the [build instructions](docs/wing_demo.md#build-the-native-example) for GCC, Clang and MSVC.

## What happens at the optimized designs?

### Structural sizing

At equal lift, the optimized half-wingbox weighs **672.83 kg**, down from 827.43 kg (−18.68%). High-fidelity validation gives a peak regional KS value of 0.929 and a maximum sampled failure index of 0.995. Both stay below the physical limit of 1.00. Three regional KS values exceed the tighter design bound of 0.88.

![Failure index over the optimized wingbox for the model and high-fidelity validation, plotted with a shared scale.](docs/images/validation.png)

The wingbox views show the response at 1.5 times the cruise displacement. The **273×** and **135×** speedups refer to one coupled analysis and one total derivative evaluation at the separate design $C_0$. Both timings exclude trim. [All four timing comparisons](examples/stw/timings.csv) use eight CPU processes, with an additional RTX A6000 for the model.

### Mission fuel

At fixed sizing, the shape optimization predicts a fuel saving. High-fidelity validation reverses that trend. Each comparison uses its own independently trimmed baseline.

| Mission fuel | Initial | Final | Change |
| --- | ---: | ---: | ---: |
| Our Method | 11,798.5 kg | 10,860.4 kg | −7.95% |
| High-Fidelity Validation | 11,275.8 kg | 11,334.3 kg | +0.52% |

![Final shape constraints. High-fidelity validation exceeds the bounds on angle of attack, wing loading, surface measure and both skin KS values.](docs/images/limits.png)

The vertical line marks **100% of each row’s limit**. A dagger marks a high-fidelity (HF) value above that bound. For regional KS measures the design bound is 0.88. The maximum sampled failure index has a physical limit of 1.00.

### Surface pressure

![Surface pressure at a common wing geometry and angle of attack with seven spanwise stations and three detailed chordwise comparisons.](docs/images/pressure.png)

At $C_0$, both methods use the same deformed geometry and angle of attack. The three lower panels compare pressure along the chord at 10%, 50% and 95% of the semispan. The [study data notes](examples/stw/README.md) distinguish the original manuscript figures from the plot generated by this repository.

## Experiment environment

The full study used two Linux environments. Bash scripts launched the jobs. Python drivers coordinated the coupled analysis, optimization and high-fidelity validation. A separate Python process ran the frozen model on the GPU. The [public examples](#quick-start) run independently of this setup.

| Component | Implementation and role |
| --- | --- |
| Coupling and optimization | Python with OpenMDAO and MPhys. Both optimizations used SciPy’s SLSQP algorithm. |
| Structural response and transfer | [TACS](https://smdogroup.github.io/tacs/interfaces.html) and [FUNtoFEM](https://github.com/smdogroup/funtofem) expose C++ routines to Python for finite-element analysis and MELD load and displacement transfer. |
| High-fidelity aerodynamics | [ADflow](https://mdolab-adflow.readthedocs-hosted.com/en/latest/install.html) solves the flow equations in Fortran. The [CGNS library](https://cgns.org/general/start.html) provides C routines for mesh I/O. |
| Frozen model | PyTorch runs ATsurf-L with CUDA. Network evaluation and surface-force integration use double precision. |

For the timing comparisons, both methods used eight single-threaded MPI processes on an Intel Core i9-14900. The foundation-model runs also used an NVIDIA RTX A6000. The high-fidelity runs used the CPU alone.

### Settings for the 12% margin experiments

Both cases use a regional KS design bound of **0.88** and a physical strength limit of **1.00**. The margin belongs to the optimization problem. It does not change the software dependencies.

| Case | Design variables | Optimizer | MPI ranks | Regional KS bound |
| --- | --- | --- | ---: | ---: |
| Structural sizing | 333 sizing variables and angle of attack | SLSQP | 8 | 0.88 |
| Mission fuel | 100 shape variables with fixed sizing | SLSQP | 8 | 0.88 |

The final mission-fuel log records SciPy 1.11.2. The final logs do not list every package version. The [earlier environment inventory](docs/reference_environment.md) documents the CPU container and GPU worker for comparison.

### Linux MPI launcher

[`scripts/run_container.sh`](scripts/run_container.sh) adapts the CPU launcher used in the mission-fuel experiment. It retains the CPU affinity, eight MPI ranks and one thread per rank. A separate host process handled GPU inference. The public wrapper replaces machine-specific paths with environment variables.

Preview the command without MPI, a GPU or any private inputs. The CPU list and driver name below are examples.

```sh
bash scripts/run_container.sh --dry-run 0-7 driver.py --route FM
```

To run your own driver inside a configured Linux container, set `BASHRC_MDOLAB` to a trusted environment script and `STW_WORKDIR` to the working directory. Supply an allocated CPU list, your Python entry point and its arguments. The launcher forwards those arguments unchanged. Your driver supplies the case constraints. The public [study script](study.py) checks the reported values against the 12% setting.

## Resources

| Resource | Use |
| --- | --- |
| [AeroTransformer](https://github.com/tum-pbs/AeroTransformer) · [ATsurf-L weights](https://huggingface.co/thuerey-group/AeroTransformer/tree/main/ATsurf_L) | Upstream aerodynamic model and pretrained checkpoint |
| [Simple Transonic Wing benchmark](https://mdobenchmarks.github.io/MDOAeroelasticBenchmark/stw/index.html) | Reference wing and benchmark definitions |
| [Comparison tools](docs/comparisons.md) | Compare paired objectives or operation timings from your own CSV files |
| [Wing demo derivation](docs/wing_demo.md) | Check the transfer and its two derivative contributions |
