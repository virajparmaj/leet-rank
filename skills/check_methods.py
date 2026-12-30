"""Small offline checks for coverage-sensitive methods from the statement reviews."""

import sqlite3
from bisect import bisect_right
from collections import Counter
from itertools import product
from statistics import median


def check(condition, problem):
    if not condition:
        raise ValueError(f"Method check failed for {problem}")


def verify():
    # 398. Every sequence of replacement tickets is equally likely.
    for n in range(1, 7):
        frequencies = Counter()
        stream = [x for _ in range(n) for x in (0, 1)]
        for tickets in product(*(range(j) for j in range(1, n + 1))):
            matches = 0
            for index, value in enumerate(stream):
                if value == 1:
                    if tickets[matches] == 0:
                        chosen = index
                    matches += 1
            frequencies[chosen] += 1
        check(
            set(frequencies) == set(range(1, 2 * n, 2)) and len(set(frequencies.values())) == 1, "398"
        )

    # 981. The predecessor can be absent, an exact hit or a stale observation.
    data = {"a": [(2, "x"), (6, "y")], "b": [(4, "z")]}
    for key, time in product(("a", "b", "missing"), range(9)):
        writes = data.get(key, [])
        end = bisect_right(writes, time, key=lambda item: item[0])
        value = writes[end - 1][1] if end else ""
        check(value == next((v for t, v in reversed(writes) if t <= time), ""), "981")

    # 1093. Stress the two central ranks, empty bins and even counts.
    for bins in product(range(4), repeat=4):
        total = sum(bins)
        if not total:
            continue
        values = [i for i, n in enumerate(bins) for _ in range(n)]
        centers = [(total + 1) // 2, total // 2 + 1]
        estimate = (
            sum(next(i for i in range(len(bins)) if sum(bins[: i + 1]) >= rank) for rank in centers) / 2
        )
        check(estimate == median(values), "1093")

    db = sqlite3.connect(":memory:")
    try:
        # 1141. Inclusive reporting period and repeated observations on the same day.
        counts = db.execute("""
            WITH activity(day, user) AS (VALUES ('2019-06-27',1), ('2019-06-28',1),
                ('2019-06-28',1), ('2019-07-27',1), ('2019-07-27',2), ('2019-07-28',2))
            SELECT day, count(DISTINCT user) FROM activity
            WHERE day BETWEEN '2019-06-28' AND '2019-07-27' GROUP BY day ORDER BY day
        """).fetchall()
        check(counts == [("2019-06-28", 1), ("2019-07-27", 2)], "1141")
        # 1341. Outside-month votes affect only the first ranking. Exercise both ties.
        winners = db.execute("""
            WITH votes(person, film, date, score) AS (VALUES
                ('Z','B','2020-02-29',4), ('Z','A','2020-02-01',4),
                ('A','B','2020-01-31',5), ('A','C','2020-03-01',5)),
            people AS (SELECT person FROM votes GROUP BY person
                       ORDER BY count(*) DESC, person LIMIT 1),
            films AS (SELECT film FROM votes WHERE date >= '2020-02-01' AND date < '2020-03-01'
                      GROUP BY film ORDER BY avg(score) DESC, film LIMIT 1)
            SELECT person, film FROM people CROSS JOIN films
        """).fetchone()
        check(winners == ("A", "A"), "1341")
    finally:
        db.close()
    return ("398", "981", "1093", "1141", "1341")
