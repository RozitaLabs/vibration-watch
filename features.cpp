// Read one acceleration sample per line. Emit one row per complete window.
#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <string>

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    int size;
    try {
        std::size_t used;
        size = std::stoi(argv[1], &used);
        if (used != std::string(argv[1]).size() || size < 2) return 2;
    } catch (const std::exception&) { return 2; }

    std::string line;
    int n = 0;
    long long index = 0;
    double mean = 0, m2 = 0, lo = 0, hi = 0;
    std::cout << std::setprecision(15);
    while (std::getline(std::cin, line)) {
        double x;
        try {
            std::size_t used;
            x = std::stod(line, &used);
            if (used != line.size() || !std::isfinite(x)) return 3;
        } catch (const std::exception&) { return 3; }
        if (!n) lo = hi = x;
        lo = std::min(lo, x);
        hi = std::max(hi, x);
        // Welford update removes DC offset without storing a window.
        double delta = x - mean;
        mean += delta / ++n;
        m2 += delta * (x - mean);
        if (!std::isfinite(m2)) return 3;
        if (n == size) {
            double rms = std::sqrt(std::max(0.0, m2 / n));
            double peak = std::max(hi - mean, mean - lo);
            std::cout << index++ << ' ' << rms << ' ' << (rms ? peak / rms : 0) << '\n';
            mean = m2 = n = 0;
        }
    }
    if (n) std::cerr << "Discarded " << n << " trailing samples\n";
    return 0;
}
