# Virtual work on a synthetic half-wing

This example checks how forces computed at panel centroids can be distributed
to nodes while preserving discrete virtual work. All coordinates and pressures
are invented for this exercise. The Python version requires only NumPy.
The C++17 version uses the standard library. Both run without data files.

Run these commands from the repository root.

```sh
python -m pip install numpy
python wing_demo.py
```

The script exits with an error if either the work comparison or any derivative
check fails. To change the central difference step, call `run_demo(step=1e-4)`
from Python. Each entry in the returned `derivatives` dictionary pairs an
analytic value with its numerical estimate.

## From panel pressures to nodal forces

The flat half-wing has six nodes and four triangular panels. Coordinates
$(x,y,z)$ in metres point aft, outboard and up. Each row of $B$ has weight
$1/3$ at the three vertices of a panel and zero elsewhere. Multiplying the
node coordinates $X$ by $B$ gives the panel centroids.

At each centroid, prescribe a lower minus upper pressure jump of
$p = 800 - 150x - 180y$ Pa. For ordered vertices $a,b,c$, the upward area
vector is $A = (b-a) \times (c-a) / 2$. A panel exerts force $F = pA$.
For example, the first panel has area 0.5 m² and pressure jump 680 Pa,
so its three vertices each receive one third of 340 N upward. Contributions
from adjacent panels add at shared nodes. The four panels together exert
874 N upward.

Each row of $D$ holds a nodal virtual displacement $0.0025y^2(0,0.2,1)$
in metres. The same averaging matrix maps these displacements to the
centroids. Its transpose maps panel
forces to nodes. Using the sum of componentwise products as the inner product
gives

$$
W = \langle BD, F \rangle = \langle D, B^T F \rangle.
$$

Both calculations give **2.478333333 J** for the example displacement.
This identity checks the discrete transfer. It makes no claim about the
accuracy of the prescribed pressure field.

## Two contributions to the shape derivative

The dimensionless parameter $s$ raises each node by $0.05sy^2$ metres and
moves trailing-edge nodes aft by $0.1sy$ metres, using the initial $y$ in
metres. The virtual displacement $D$ stays fixed. The pressure samples
change as the centroids move, and the area vectors change as the triangles
tilt and widen. The product rule gives

$$
\frac{dW}{ds} = \left\langle BD, \frac{dp}{ds}A \right\rangle
  + \left\langle BD, p\frac{dA}{ds} \right\rangle .
$$

For each check the script recomputes nodal work at $s=+h$ and $s=-h$,
then divides the difference by $2h$. The default step is $h=10^{-5}$.

| Quantity varied | Quantity held at the initial shape | Analytic (J) | Central difference (J) |
| --- | --- | ---: | ---: |
| Pressure jump | Area vectors | −0.047083333 | −0.047083333 |
| Area vectors | Pressure jump | 0.391416667 | 0.391416667 |
| Both | Neither | 0.344333333 | 0.344333333 |

Moving the trailing edge aft lowers the sampled pressure. The larger area
more than offsets that decrease. Freezing either term would miss part of
the total derivative.

## Build the native example

The [standalone C++17 implementation](../cpp/wing_demo.cpp) uses the same
coordinates, pressure law and displacement as the Python demo. The triangle
loop averages nodal displacements and adds one third of each panel force
to each incident node. This implements the actions of $B$ and $B^T$
without forming a dense matrix.

From the repository root on Linux or macOS, use GCC or Clang.

```sh
mkdir -p local
c++ -std=c++17 -O2 -Wall -Wextra cpp/wing_demo.cpp -o local/wing_demo
./local/wing_demo
```

On Windows, use a Visual Studio Developer PowerShell.

```powershell
New-Item -ItemType Directory -Force -Path local | Out-Null
cl.exe /std:c++17 /EHsc /O2 /Fo:local/wing_demo.obj /Fe:local/wing_demo.exe cpp/wing_demo.cpp
./local/wing_demo.exe
```

The six vertical forces sum to **874 N**. The program exits with a nonzero
status if the resultant, discrete work identity or any of the three
derivative checks fails. This teaching example runs independently of TACS,
MELD and the production solver.
