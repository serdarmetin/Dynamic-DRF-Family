#include <algorithm>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iostream>
#include <queue>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

using Vec = std::vector<double>;

struct Task {
    std::size_t id;
    Vec d;
    double ds;
    long long drf_rounds = 0;
    long long pdrf_rounds = 0;
};

struct HeapItem { double share; std::size_t i; };

struct Later {
    bool operator()(const HeapItem& a, const HeapItem& b) const {
        if (a.share != b.share) return a.share > b.share;
        return a.i > b.i;
    }
};

std::vector<Task> read_demands(const std::string& path, const Vec& capacity) {
    std::ifstream file(path);
    if (!file) throw std::runtime_error("Cannot open input CSV: " + path);

    std::string line;
    if (!std::getline(file, line)) throw std::runtime_error("CSV is empty.");
    std::vector<Task> tasks;
    std::size_t row_id = 0;

    while (std::getline(file, line)) {
        if (line.empty()) { ++row_id; continue; }
        std::stringstream ss(line);
        std::string field;
        Vec d;
        while (std::getline(ss, field, ',')) {
            const double value = std::stod(field);
            if (!std::isfinite(value) || value < 0.0)
                throw std::runtime_error("Demand values must be finite and nonnegative.");
            d.push_back(value);
        }
        if (d.size() != capacity.size())
            throw std::runtime_error("Demand-vector dimension does not match capacity.");

        double ds = 0.0;
        for (std::size_t j = 0; j < d.size(); ++j)
            ds = std::max(ds, d[j] / capacity[j]);

        if (ds > 0.0) tasks.push_back({row_id, d, ds});
        ++row_id;
    }
    if (tasks.empty()) throw std::runtime_error("No positive-demand vectors found.");
    return tasks;
}

void run_drf(std::vector<Task>& tasks, const Vec& capacity) {
    Vec consumed(capacity.size(), 0.0);
    std::priority_queue<HeapItem, std::vector<HeapItem>, Later> heap;
    for (std::size_t i = 0; i < tasks.size(); ++i) heap.push({0.0, i});

    while (!heap.empty()) {
        const HeapItem x = heap.top();
        heap.pop();
        const Vec& d = tasks[x.i].d;

        bool feasible = true;
        for (std::size_t j = 0; j < capacity.size(); ++j) {
            if (consumed[j] + d[j] > capacity[j]) { feasible = false; break; }
        }
        if (!feasible) break;

        for (std::size_t j = 0; j < capacity.size(); ++j) consumed[j] += d[j];
        ++tasks[x.i].drf_rounds;
        heap.push({x.share + tasks[x.i].ds, x.i});
    }
}

void run_pdrf(std::vector<Task>& tasks, const Vec& capacity) {
    Vec cycle_demands(capacity.size(), 0.0);
    for (const Task& task : tasks)
        for (std::size_t j = 0; j < capacity.size(); ++j)
            cycle_demands[j] += task.d[j] / task.ds;

    double k = INFINITY;
    for (std::size_t j = 0; j < capacity.size(); ++j)
        if (cycle_demands[j] > 0.0)
            k = std::min(k, capacity[j] / cycle_demands[j]);

    for (Task& task : tasks)
        task.pdrf_rounds = static_cast<long long>(std::floor(k / task.ds));
}

int main(int argc, char** argv) {
    if (argc != 4) {
        std::cerr << "Usage: " << argv[0] << " demands.csv C_cpu C_memory\n";
        return 1;
    }
    try {
        Vec capacity = {std::stod(argv[2]), std::stod(argv[3])};
        if (!std::isfinite(capacity[0]) || !std::isfinite(capacity[1]) ||
            capacity[0] <= 0.0 || capacity[1] <= 0.0)
            throw std::runtime_error("Capacities must be finite and positive.");

        std::vector<Task> tasks = read_demands(argv[1], capacity);
        const auto start = std::chrono::steady_clock::now();
        run_drf(tasks, capacity);
        const auto drf_end = std::chrono::steady_clock::now();
        run_pdrf(tasks, capacity);
        const auto pdrf_end = std::chrono::steady_clock::now();

        const double drf_ms = std::chrono::duration<double, std::milli>(drf_end-start).count();
        const double pdrf_ms = std::chrono::duration<double, std::milli>(pdrf_end-drf_end).count();

        long long differing = 0;
        for (const Task& task : tasks)
            if (task.drf_rounds != task.pdrf_rounds) ++differing;

        std::ofstream out("allocations.csv");
        if (!out) throw std::runtime_error("Cannot create allocations.csv");
        out << "tasks=" << tasks.size() << '\n'
            << "DRF_ms=" << drf_ms << '\n'
            << "PDRF_ms=" << pdrf_ms << '\n'
            << "different_task_allocations=" << differing << "\n\n"
            << "task,drf_rounds,pdrf_rounds,pdrf_minus_drf\n";
        for (const Task& task : tasks)
            out << task.id << ',' << task.drf_rounds << ',' << task.pdrf_rounds
                << ',' << task.pdrf_rounds-task.drf_rounds << '\n';

        std::cout << "tasks=" << tasks.size() << '\n'
                  << "DRF_ms=" << drf_ms << '\n'
                  << "PDRF_ms=" << pdrf_ms << '\n'
                  << "different_task_allocations=" << differing << '\n';
    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << '\n';
        return 1;
    }
}
