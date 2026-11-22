#!/usr/bin/env python3
"""Exact finite-state checks of the DPDRF departure-trigger equations.

Uses only the standard library. These small examples validate bookkeeping and
renewal identities; they do not estimate the performance of the recorded pilots.
"""
from collections import deque
from fractions import Fraction as F


def solve(matrix, rhs):
    """Solve all RHS columns together by exact Gauss-Jordan elimination."""
    size = len(matrix)
    width = len(rhs[0])
    rows = [list(matrix[i]) + list(rhs[i]) for i in range(size)]
    for col in range(size):
        pivot = next(i for i in range(col, size) if rows[i][col])
        rows[col], rows[pivot] = rows[pivot], rows[col]
        scale = rows[col][col]
        rows[col] = [x / scale for x in rows[col]]
        for i in range(size):
            if i != col and rows[i][col]:
                scale = rows[i][col]
                rows[i] = [x - scale * y for x, y in zip(rows[i], rows[col])]
    return [row[size:size + width] for row in rows]


def column(rows, j):
    return [row[j] for row in rows]


def matvec(matrix, vector):
    return [sum(x * y for x, y in zip(row, vector)) for row in matrix]


def check(capacity, demands, initial_counts, epsilon):
    """Enumerate exact reachable states (counts, target, reference totals)."""
    resources = len(capacity)
    types = len(demands)
    shares = tuple(max(F(d[r], capacity[r]) for r in range(resources))
                   for d in demands)
    arrival_rate = F(2)
    departure_rate = F(1)
    probabilities = (F(1, types),) * types

    def allocation(counts, target):
        tasks = tuple(target // ds for ds in shares)
        used = tuple(sum(counts[j] * tasks[j] * demands[j][r]
                         for j in range(types)) for r in range(resources))
        return tasks, used

    def full(counts):
        total = sum(counts)
        assert total > 0
        pivot = max(ds for ds, count in zip(shares, counts) if count)
        scaled = [sum(counts[j] * pivot / shares[j] * demands[j][r]
                      for j in range(types)) for r in range(resources)]
        k = min(F(capacity[r]) / scaled[r] for r in range(resources) if scaled[r])
        if k < 1:
            return None
        target = k * pivot
        tasks, used = allocation(counts, target)
        assert all(tasks[j] >= 1 for j in range(types) if counts[j])
        assert all(used[r] <= capacity[r] for r in range(resources))
        return counts, target, used

    def edges(state):
        counts, target, reference = state
        tasks, used = allocation(counts, target)
        result = []
        for j in range(types):
            new = list(counts)
            new[j] += 1
            new = tuple(new)
            rate = arrival_rate * probabilities[j]
            fits = tasks[j] >= 1 and all(
                used[r] + tasks[j] * demands[j][r] <= capacity[r]
                for r in range(resources))
            if fits:
                result.append(('buffer', rate, (new, target, reference), 0, 0))
            else:
                destination = full(new)
                plus = minus = 0
                if destination:
                    after, _ = allocation(new, destination[1])
                    plus = after[j] + sum(counts[t] * max(after[t] - tasks[t], 0)
                                          for t in range(types))
                    minus = sum(counts[t] * max(tasks[t] - after[t], 0)
                                for t in range(types))
                result.append(('A_success' if destination else 'A_failure',
                               rate, destination, plus, minus))
            if not counts[j]:
                continue
            remaining = list(counts)
            remaining[j] -= 1
            remaining = tuple(remaining)
            post_used = tuple(used[r] - tasks[j] * demands[j][r]
                              for r in range(resources))
            trigger = sum(remaining) > 0 and all(
                post_used[r] < (1 - epsilon) * reference[r]
                for r in range(resources) if reference[r] > 0)
            rate = counts[j] * departure_rate
            if not trigger:
                result.append(('ordinary', rate,
                               (remaining, target, reference), 0, 0))
            else:
                destination = full(remaining)
                plus = minus = 0
                if destination:
                    after, _ = allocation(remaining, destination[1])
                    plus = sum(remaining[t] * max(after[t] - tasks[t], 0)
                               for t in range(types))
                    minus = sum(remaining[t] * max(tasks[t] - after[t], 0)
                                for t in range(types))
                result.append(('D_success' if destination else 'D_failure',
                               rate, destination, plus, minus))
        assert sum(edge[1] for edge in result) == (
            arrival_rate + sum(counts) * departure_rate)
        return result

    start = full(tuple(initial_counts))
    assert start is not None
    states = [start]
    position = {start: 0}
    queue = deque([start])
    while queue:
        for _, _, destination, _, _ in edges(queue.popleft()):
            if destination is not None and destination not in position:
                position[destination] = len(states)
                states.append(destination)
                queue.append(destination)
        assert len(states) < 250, 'Keep exact checks small'
    size = len(states)
    omega = [[F(0)] * size for _ in states]
    gamma = [[F(0)] * size for _ in states]
    q = [arrival_rate + sum(state[0]) * departure_rate for state in states]
    # Rewards: one, utilization per resource, buffered arrivals, successful
    # attempts by trigger, failure by trigger, starts, stops, ordinary departures,
    # integrated population.
    labels = (['one'] + ['u' + str(r) for r in range(resources)]
              + ['buffer', 'A_s', 'D_s', 'A_f', 'D_f', 'plus', 'minus',
                 'ordinary', 'population'])
    rewards = {label: [F(0)] * size for label in labels}
    for i, state in enumerate(states):
        rewards['one'][i] = F(1)
        rewards['population'][i] = F(sum(state[0]))
        _, used = allocation(state[0], state[1])
        for r in range(resources):
            rewards['u' + str(r)][i] = F(used[r], capacity[r])
        for kind, rate, destination, plus, minus in edges(state):
            if kind in ('buffer', 'ordinary'):
                omega[i][position[destination]] += rate
                rewards[kind][i] += rate
            elif destination is not None:
                gamma[i][position[destination]] += rate
                rewards['A_s' if kind[0] == 'A' else 'D_s'][i] += rate
            else:
                rewards['A_f' if kind[0] == 'A' else 'D_f'][i] += rate
            rewards['plus'][i] += rate * plus
            rewards['minus'][i] += rate * minus
    interval = [[(q[i] if i == j else F(0)) - omega[i][j]
                 for j in range(size)] for i in range(size)]
    lifetime = [[interval[i][j] - gamma[i][j]
                 for j in range(size)] for i in range(size)]
    rhs = [[rewards[label][i] for label in labels] for i in range(size)]
    ix = {label: j for j, label in enumerate(labels)}
    block = solve(interval, rhs)
    whole = solve(lifetime, rhs)
    get_b = lambda key: column(block, ix[key])
    get_w = lambda key: column(whole, ix[key])
    time = get_b('one')
    life = get_w('one')
    e_a = [x + y for x, y in zip(get_b('A_s'), get_b('A_f'))]
    e_d = [x + y for x, y in zip(get_b('D_s'), get_b('D_f'))]
    for i in range(size):
        assert e_a[i] + e_d[i] == 1
        assert get_b('buffer')[i] == arrival_rate * time[i] - e_a[i]
        assert (get_w('buffer')[i] + get_w('A_s')[i] + get_w('A_f')[i]
                == arrival_rate * life[i])
        assert get_w('A_f')[i] + get_w('D_f')[i] == 1
        assert (get_w('ordinary')[i] + get_w('D_s')[i] + get_w('D_f')[i]
                == departure_rate * get_w('population')[i])
        assert time[i] >= 1 / q[i] and life[i] >= 1 / q[i]
        assert sum(lifetime[i]) == rewards['A_f'][i] + rewards['D_f'][i]
        for r in range(resources):
            assert 0 <= get_b('u' + str(r))[i] <= time[i]
            assert 0 <= get_w('u' + str(r))[i] <= life[i]
    if epsilon == 1:
        assert all(value == 1 for value in e_a)
        assert not any(get_w('D_s'))
    else:
        assert any(get_w('D_s'))
        assert any(value < 1 for value in e_a)
    # First successful-reset kernel over all live states (zero columns for
    # states not reached immediately after a successful full allocation).
    kernel = solve(interval, gamma)
    renewal = [[(F(1) if i == j else F(0)) - kernel[i][j]
                for j in range(size)] for i in range(size)]
    aggregate = solve(renewal, block)
    assert aggregate == whole
    attempts = solve(renewal, [[F(1)] for _ in states])
    for i in range(size):
        assert attempts[i][0] == get_w('A_s')[i] + get_w('D_s')[i] + 1
    # The interval terminal-start/stop rewards compose into lifetime costs.
    for key in ('plus', 'minus'):
        assert matvec(lifetime, get_w(key)) == rewards[key]
    second = solve(lifetime, [[2 * value] for value in life])
    assert all(second[i][0] >= life[i] ** 2 for i in range(size))
    print(f'Passed: {resources} resource(s), epsilon={epsilon}, {size} states; '
          'interval/lifetime counts, trigger split, utilization, operations, '
          'renewal aggregation, and second moments.')


def main():
    for epsilon in (F(1, 10), F(1, 4), F(1)):
        check((6,), ((1,), (2,)), (1, 1), epsilon)
        check((4, 4), ((1, 1), (2, 1), (1, 2)), (1, 1, 0), epsilon)


if __name__ == '__main__':
    main()
