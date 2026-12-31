# Foundation Model-Based Aerostructural MDO

**Large-Scale Gradient-Based Aerostructural Optimization Using Pretrained Aerodynamic Foundation Models**

Hongyi Gao · Aoran Tian · Bingran Wang · The University of Sydney

[Quick start](#quick-start) · [Wing demo](docs/wing_demo.md) · [Study data](examples/stw/) · [Validation](#what-happens-at-the-optimized-designs) · [Resources](#resources)

How can a model that predicts surface pressure and skin friction supply the loads **and derivatives** needed to optimize a flexible wing? Our study places a frozen aerodynamic foundation model between two differentiable mappings. The first maps the deformed wing to the model input. The second integrates predicted fields on that same deformed surface and distributes the loads to its vertices.

![The two aerodynamic components in a common design loop. The frozen model and its input and output mappings replace ADflow. Both variants exchange loads and displacements with TACS.](docs/images/overview.png)

This companion repository includes a **CPU demonstration**, selected tabulated results and scripts to check the reported comparisons. The production coupled solver, optimization inputs and raw simulation fields remain outside this release. The examples run without a GPU, model weights or a CFD installation.

## Quick start

Clone the repository and recompute selected results from Tables 2, 8 and 9 with Python 3.10 or newer. This first command sequence uses only the standard library.

```sh
git clone https://github.com/RADO-Lab-USyd/foundation-model-based-aerostructural-mdo.git
cd foundation-model-based-aerostructural-mdo
python study.py
```

For the wing example and figure, install NumPy and Matplotlib in your Python environment.

```sh
python -m pip install -r requirements.txt
python wing_demo.py
python plot_limits.py
```

The demo checks the work and gradient identities below. The plot command writes [the constraint comparison](docs/images/limits.png) to `local/limits.png`. Pass a path such as `local/limits.pdf` for a vector figure.

## How the two mappings work

A wing deformation changes both the predicted flow and the area and direction over which each force acts. The [six-node example](docs/wing_demo.md) separates these effects with an analytic pressure field on four triangles. It uses a small, synthetic mesh so that every matrix entry and derivative can be checked directly.

If $B$ averages vertex displacements at panel centroids, $B^T$ distributes panel forces to the vertices. For virtual displacements $D$ and panel forces $F$, the discrete work is identical on both sides.

$$
\langle BD, F\rangle_F = \langle D, B^T F\rangle_F
$$

Running `wing_demo.py` gives **2.478333333 J** on both sides. It checks the pressure and area-vector contributions to the derivative separately against central differences, then checks their sum.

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

## Resources

| Resource | Use |
| --- | --- |
| [AeroTransformer](https://github.com/tum-pbs/AeroTransformer) · [ATsurf-L weights](https://huggingface.co/thuerey-group/AeroTransformer/tree/main/ATsurf_L) | Upstream aerodynamic model and pretrained checkpoint |
| [Simple Transonic Wing benchmark](https://mdobenchmarks.github.io/MDOAeroelasticBenchmark/stw/index.html) | Reference wing and benchmark definitions |
| [Comparison tools](docs/comparisons.md) | Compare paired objectives or operation timings from your own CSV files |
| [Wing demo derivation](docs/wing_demo.md) | Check the transfer and its two derivative contributions |

Run all checks from the repository root after installing the dependencies.

```sh
python -m unittest discover -s tests -v
```
