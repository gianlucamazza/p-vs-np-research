// Exhaustive independent SAT-04 audit. Evaluate each candidate full assignment
// against its individual implication clauses, then compare complete truth rows.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <vector>

using Bits = std::uint32_t;

struct Trial {
    Bits forbidden_arcs;
    Bits suffix_bit;
};

struct Result {
    unsigned n;
    unsigned connected = 0;
    unsigned peak = 0;
    unsigned maximizers = 0;
    unsigned star_maximizers = 0;
};

unsigned parity(Bits set) {
    unsigned p = 0;
    while (set) {
        set &= set - 1;
        p ^= 1;
    }
    return p;
}

Result enumerate(unsigned n) {
    // n<=5 makes every complete suffix truth table fit into 32 bits.
    const Bits count = Bits{1} << n;
    unsigned arc_count = 0;
    Bits arc[5][5]{};
    for (unsigned i = 0; i < n; ++i)
        for (unsigned j = 0; j < n; ++j)
            if (i != j) arc[i][j] = Bits{1} << arc_count++;

    std::vector<Bits> cuts;
    for (Bits side = 1; side < count - 1; side += 2) {
        Bits crossing = 0;
        for (unsigned i = 0; i < n; ++i)
            for (unsigned j = 0; j < n; ++j)
                if (((side >> i) ^ (side >> j)) & 1)
                    crossing |= arc[i][j];
        cuts.push_back(crossing);
    }
    std::vector<Bits> stars;
    for (unsigned sink = 0; sink < n; ++sink) {
        Bits star = 0;
        for (unsigned i = 0; i < n; ++i) star |= arc[i][sink];
        stars.push_back(star);
    }
    std::array<std::vector<Trial>, 32> trials;
    for (Bits x = 0; x < count; ++x) {
        for (Bits y = 0; y < count; ++y) {
            if ((x & ~y) || parity(x) != parity(y)) continue;
            Bits forbidden = 0;
            for (unsigned i = 0; i < n; ++i) {
                for (unsigned j = 0; j < n; ++j) {
                    if (((x >> i) & 1) && !((y >> j) & 1))
                        forbidden |= arc[i][j];
                }
            }
            trials[x].push_back({forbidden, Bits{1} << y});
        }
    }

    Result result{n};
    for (Bits graph = 0; graph < (Bits{1} << arc_count); ++graph) {
        if (std::any_of(cuts.begin(), cuts.end(),
                        [graph](Bits cut) { return (cut & graph) == 0; })) continue;
        ++result.connected;
        std::array<Bits, 32> rows{};
        for (Bits x = 0; x < count; ++x)
            for (const Trial& trial : trials[x])
                if (!(trial.forbidden_arcs & graph)) rows[x] |= trial.suffix_bit;
        std::sort(rows.begin(), rows.begin() + count);
        unsigned distinct = 0;
        Bits previous = 0;
        for (Bits x = 0; x < count; ++x) {
            if (rows[x] != previous) ++distinct;
            previous = rows[x];
        }
        if (distinct < result.peak) continue;
        if (distinct > result.peak) {
            result.peak = distinct;
            result.maximizers = 0;
            result.star_maximizers = 0;
        }
        ++result.maximizers;
        if (std::find(stars.begin(), stars.end(), graph) != stars.end())
            ++result.star_maximizers;
    }
    if (n >= 3 && result.peak != count - n) throw std::logic_error("peak mismatch");
    if (n >= 4 && result.maximizers != result.star_maximizers)
        throw std::logic_error("extremizer mismatch");
    return result;
}

int main() {
    std::cout << "{\n  \"graphs\": [\n";
    for (unsigned n = 2; n <= 5; ++n) {
        const auto r = enumerate(n);
        std::cout << "    {\"n\":" << r.n << ",\"weakly_connected\":" << r.connected
                  << ",\"peak_nonempty\":" << r.peak << ",\"maximizers\":" << r.maximizers
                  << ",\"in_star_maximizers\":" << r.star_maximizers << "}"
                  << (n == 5 ? "\n" : ",\n");
    }
    std::cout << "  ]\n}\n";
}
