"""Check virtual work and its shape derivative on a synthetic half-wing."""

import numpy as np


# Leading and trailing edges at three span stations, in metres.
NODES = np.array([
    [0.0, 0.0, 0.0], [1.0, 0.0, 0.0],
    [0.2, 1.0, 0.0], [1.0, 1.0, 0.0],
    [0.4, 2.0, 0.0], [1.0, 2.0, 0.0],
])
PANELS = np.array([[0, 1, 2], [1, 3, 2], [2, 3, 4], [3, 5, 4]])
B = np.zeros((len(PANELS), len(NODES)))
B[np.arange(len(PANELS))[:, None], PANELS] = 1 / 3

# Synthetic pressure jump in Pa, with a constant spatial gradient in Pa/m.
GRADIENT = np.array([-150.0, -180.0, 0.0])


def pressure(nodes):
    """Sample lower minus upper pressure at each triangle centroid."""
    return 800.0 + (B @ nodes) @ GRADIENT


def edges(nodes):
    """Return the two oriented edges from the first vertex of each triangle."""
    a, b, c = nodes[PANELS.T]
    return b - a, c - a


def area_vectors(nodes):
    """Return upward-oriented area vectors in square metres."""
    u, v = edges(nodes)
    return 0.5 * np.cross(u, v)


def run_demo(step=1e-5):
    """Return work in joules and (analytic, central difference) derivative pairs."""
    if not np.isfinite(step) or step <= 0:
        raise ValueError("step must be positive and finite")

    # X(s) = NODES + s * direction bends the wing and extends the trailing edge.
    y = NODES[:, 1]
    direction = np.zeros_like(NODES)
    direction[1::2, 0] = 0.1 * y[1::2]
    direction[:, 2] = 0.05 * y**2

    # This virtual displacement stays fixed as the shape changes.
    displacement = (0.0025 * y**2)[:, None] * np.array([0.0, 0.2, 1.0])
    panel_displacement = B @ displacement
    p = pressure(NODES)
    area = area_vectors(NODES)
    forces = p[:, None] * area
    nodal_forces = B.T @ forces

    dp = (B @ direction) @ GRADIENT
    u, v = edges(NODES)
    du, dv = edges(direction)
    darea = 0.5 * (np.cross(du, v) + np.cross(u, dv))
    field = np.sum(panel_displacement * (dp[:, None] * area))
    geometry = np.sum(panel_displacement * (p[:, None] * darea))

    def work(field_s, geometry_s):
        # Vary the pressure samples and area vectors independently.
        jump = pressure(NODES + field_s * direction)
        vectors = area_vectors(NODES + geometry_s * direction)
        loads = B.T @ (jump[:, None] * vectors)
        return np.sum(displacement * loads)

    def central(a, b):
        return (work(a * step, b * step) - work(-a * step, -b * step)) / (2 * step)

    return {
        "panel_work": np.sum(panel_displacement * forces),
        "nodal_work": np.sum(displacement * nodal_forces),
        "derivatives": {
            "pressure": (field, central(1, 0)),
            "area_vector": (geometry, central(0, 1)),
            "total": (field + geometry, central(1, 1)),
        },
    }


def main():
    result = run_demo()
    print(f"Panel work (J)  {result['panel_work']:.9f}")
    print(f"Nodal work (J)  {result['nodal_work']:.9f}")
    np.testing.assert_allclose(result["panel_work"], result["nodal_work"], rtol=1e-12)
    print("\ndW/ds (J)          Analytic    Central difference")
    for name, (analytic, numerical) in result["derivatives"].items():
        print(f"{name:<14} {analytic:12.9f} {numerical:21.9f}")
        np.testing.assert_allclose(analytic, numerical, rtol=1e-7, atol=1e-9)


if __name__ == "__main__":
    main()
