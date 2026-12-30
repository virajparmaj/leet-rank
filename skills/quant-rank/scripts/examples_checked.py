"""Small reference implementations for the audited subset."""
from bisect import bisect_left
from collections import deque
from itertools import product
from random import randrange


def maximum_subarray(values):
    best = ending = values[0]
    for i in range(1, len(values)):
        ending = max(values[i], ending + values[i])
        best = max(best, ending)
    return best


def maxima(values, k):
    queue = deque()
    for i, value in enumerate(values):
        while queue and queue[0] <= i - k:
            queue.popleft()
        while queue and values[queue[-1]] <= value:
            queue.pop()
        queue.append(i)
        if i >= k - 1:
            yield values[queue[0]]


class Weighted:
    def __init__(self, weights):
        self.prefix = []
        total = 0
        for weight in weights:
            total += weight
            self.prefix.append(total)

    def draw(self, uniform=randrange):
        return bisect_left(self.prefix, uniform(self.prefix[-1]) + 1)


def verify():
    for n in range(1, 7):
        for a in product((-2, 0, 1), repeat=n):
            assert maximum_subarray(a) == max(sum(a[i:j]) for i in range(n)
                                               for j in range(i+1, n+1))
            for k in range(1, n+1):
                assert list(maxima(a, k)) == [max(a[i:i+k]) for i in range(n-k+1)]
    for w in product(range(1, 5), repeat=3):
        sampler = Weighted(w)
        picks = [sampler.draw(lambda bound: u) for u in range(sum(w))]
        assert tuple(picks.count(i) for i in range(3)) == w


if __name__ == "__main__":
    verify()
