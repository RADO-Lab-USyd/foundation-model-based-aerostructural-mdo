// Independent C++17 version of the six-node example in wing_demo.py.
// Coordinates are in metres. Panel pressures are synthetic jumps in Pa.
#include <array>
#include <cmath>
#include <cstddef>
#include <iomanip>
#include <iostream>
#include <stdexcept>

struct Vec {
    double x, y, z;
};

Vec operator+(Vec a, Vec b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
Vec operator-(Vec a, Vec b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
Vec operator*(double k, Vec a) { return {k * a.x, k * a.y, k * a.z}; }
double dot(Vec a, Vec b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
Vec cross(Vec a, Vec b) {
    return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x};
}

using Nodes = std::array<Vec, 6>;
using Triangle = std::array<std::size_t, 3>;
constexpr Nodes X{{{0, 0, 0}, {1, 0, 0}, {0.2, 1, 0},
                   {1, 1, 0}, {0.4, 2, 0}, {1, 2, 0}}};
constexpr Triangle panels[] = {{0, 1, 2}, {1, 3, 2}, {2, 3, 4}, {3, 5, 4}};
constexpr Vec pressure_gradient{-150, -180, 0};

Vec mean(const Nodes& values, Triangle t) {
    return (1.0 / 3.0) * (values[t[0]] + values[t[1]] + values[t[2]]);
}

struct Result {
    Nodes forces{};
    double panel_work = 0, nodal_work = 0;
    double field = 0, geometry = 0;
};

// Separate parameters allow either term in the product rule to be held fixed.
Result evaluate(double field_step, double geometry_step) {
    Nodes direction{}, displacement{}, moved{};
    for (std::size_t i = 0; i < X.size(); ++i) {
        const double y = X[i].y;
        direction[i] = {(i % 2) ? 0.1 * y : 0, 0, 0.05 * y * y};
        displacement[i] = (0.0025 * y * y) * Vec{0, 0.2, 1};
        moved[i] = X[i] + geometry_step * direction[i];
    }

    Result r;
    for (const auto& t : panels) {
        const auto [a, b, c] = t;
        const Vec u = moved[b] - moved[a], v = moved[c] - moved[a];
        const Vec du = direction[b] - direction[a], dv = direction[c] - direction[a];
        const Vec area = 0.5 * cross(u, v);
        const Vec d_area = 0.5 * (cross(du, v) + cross(u, dv));
        const Vec centroid = mean(X, t) + field_step * mean(direction, t);
        const double p = 800.0 + dot(pressure_gradient, centroid);
        const double dp = dot(pressure_gradient, mean(direction, t));

        // B averages the virtual displacement. Its transpose scatters the force.
        const Vec virtual_motion = mean(displacement, t);
        const Vec force = p * area;
        for (auto node : t) {
            r.forces[node] = r.forces[node] + (1.0 / 3.0) * force;
        }
        r.panel_work += dot(virtual_motion, force);
        r.field += dot(virtual_motion, dp * area);
        r.geometry += dot(virtual_motion, p * d_area);
    }
    for (std::size_t i = 0; i < X.size(); ++i) {
        r.nodal_work += dot(displacement[i], r.forces[i]);
    }
    return r;
}

void check(double actual, double expected, double tolerance, const char* name) {
    if (!(std::abs(actual - expected) <= tolerance)) {
        throw std::runtime_error(name);
    }
}

int main() try {
    const Result r = evaluate(0, 0);
    double sum_z = 0;
    std::cout << std::fixed << std::setprecision(9) << "Nodal loads (N)\n";
    for (const auto& f : r.forces) {
        std::cout << f.x << ' ' << f.y << ' ' << f.z << '\n';
        sum_z += f.z;
    }
    check(sum_z, 874.0, 1e-10, "total vertical force");
    check(r.panel_work, r.nodal_work, 1e-12, "discrete virtual work");
    std::cout << "Panel work (J)  " << r.panel_work
              << "\nNodal work (J)  " << r.nodal_work
              << "\n\ndW/ds (J)          Analytic    Central difference\n";
    auto verify = [](const char* label, double analytic, double dp, double dg) {
        constexpr double h = 1e-5;
        const double fd = (evaluate(h * dp, h * dg).nodal_work
                         - evaluate(-h * dp, -h * dg).nodal_work) / (2 * h);
        std::cout << std::left << std::setw(14) << label << std::right
                  << std::setw(12) << analytic << std::setw(21) << fd << '\n';
        check(analytic, fd, 1e-8, label);
    };
    verify("pressure", r.field, 1, 0);
    verify("area_vector", r.geometry, 0, 1);
    verify("total", r.field + r.geometry, 1, 1);
    return 0;
} catch (const std::exception& error) {
    std::cerr << "Check failed for " << error.what() << '\n';
    return 1;
}
