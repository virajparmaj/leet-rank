"""Reproduce the implementations cited as verified in the sample."""
import sqlite3
from collections import Counter, deque
from itertools import product


def case_1(xs, target):
    seen = {}
    for i, x in enumerate(xs):
        if target - x in seen:
            return seen[target - x], i
        seen[x] = i


def case_217(xs):
    seen = set()
    for x in xs:
        if x in seen:
            return True
        seen.add(x)
    return False


def case_219(xs, k):
    last = {}
    for i, x in enumerate(xs):
        if x in last and i - last[x] <= k:
            return True
        last[x] = i
    return False


def case_560(xs, k):
    counts = Counter({0: 1})
    total = answer = 0
    for x in xs:
        total += x
        answer += counts[total - k]
        counts[total] += 1
    return answer


def case_933(times):
    active = deque()
    for t in times:
        active.append(t)
        while active[0] < t - 3000:
            active.popleft()
        yield len(active)


def test_against_enumeration():
    for n in range(1, 7):
        for xs in product(range(-1, 2), repeat=n):
            pairs = [(i, j) for j in range(n) for i in range(j)]
            distances = [j-i for i, j in pairs if xs[i] == xs[j]]
            assert case_217(xs) == bool(distances)
            for k in range(n+1):
                assert case_219(xs, k) == any(d <= k for d in distances)
            for k in range(-2, 3):
                matches = [(i, j) for i, j in pairs if xs[i]+xs[j] == k]
                if len(matches) == 1:
                    assert case_1(xs, k) == matches[0]
                assert case_560(xs, k) == sum(
                    sum(xs[i:j]) == k for j in range(1, n+1) for i in range(j))


def test_inclusive_velocity():
    times = [1, 2, 3001, 3002, 3003, 7000]
    assert list(case_933(times)) == [sum(t-3000 <= x <= t for x in times) for t in times]


# SQLite equivalents using small tables. No claim about a particular judge dialect.
case_175 = """
SELECT firstName, lastName, city, state FROM Person LEFT JOIN Address USING(personId)
ORDER BY personId"""
case_178 = """SELECT score, DENSE_RANK() OVER (ORDER BY score DESC) FROM Scores ORDER BY score DESC"""
case_183 = """SELECT name FROM Customers c WHERE NOT EXISTS
              (SELECT 1 FROM Orders o WHERE o.customerId=c.id)"""
case_185 = """
WITH ranked AS (SELECT *, DENSE_RANK() OVER
(PARTITION BY departmentId ORDER BY salary DESC) AS pos FROM Employee)
SELECT d.name, r.name, salary FROM ranked r JOIN Department d ON r.departmentId=d.id
WHERE pos<=3 ORDER BY d.name, r.name"""
case_1193 = """
SELECT substr(trans_date,1,7), country, count(*), sum(state='approved'),
       sum(amount), sum(CASE WHEN state='approved' THEN amount ELSE 0 END)
FROM Transactions GROUP BY 1,2 ORDER BY 1,2"""
case_1321 = """
WITH daily AS (SELECT visited_on, sum(amount) AS total FROM Customer GROUP BY 1),
rolling AS (SELECT visited_on, sum(total) OVER w AS volume, count(*) OVER w AS days
FROM daily WINDOW w AS (ORDER BY visited_on ROWS BETWEEN 6 PRECEDING AND CURRENT ROW))
SELECT visited_on, volume, round(volume/7.0,2) FROM rolling WHERE days=7 ORDER BY 1"""
case_1934 = """
SELECT s.user_id, coalesce(round(1.0*sum(c.action='confirmed')/nullif(count(c.user_id),0),2),0)
FROM Signups s LEFT JOIN Confirmations c USING(user_id) GROUP BY 1 ORDER BY 1"""


def test_relational_methods():
    db = sqlite3.connect(":memory:")
    db.executescript("""
    CREATE TABLE Person(personId,firstName,lastName);
    INSERT INTO Person VALUES(1,'a','b'),(2,'c','d');
    CREATE TABLE Address(personId,city,state);
    INSERT INTO Address VALUES(2,'Chicago','IL');
    CREATE TABLE Customers(id,name);
    INSERT INTO Customers VALUES(1,'A'),(2,'B');
    CREATE TABLE Orders(customerId);
    INSERT INTO Orders VALUES(2),(2),(NULL);
    CREATE TABLE Scores(score);
    INSERT INTO Scores VALUES(9),(9),(7);
    CREATE TABLE Employee(departmentId,name,salary);
    INSERT INTO Employee VALUES(1,'a',9),(1,'b',9),(1,'c',8),(1,'d',7),(1,'e',6),(2,'f',1);
    CREATE TABLE Department(id,name);
    INSERT INTO Department VALUES(1,'X'),(2,'Y');
    CREATE TABLE Transactions(trans_date,country,state,amount);
    INSERT INTO Transactions VALUES('2024-01-01','US','declined',1),
    ('2024-01-02','US','approved',2),('2025-01-02','US','declined',3);
    CREATE TABLE Customer(visited_on,amount);
    INSERT INTO Customer VALUES(1,1),(1,1),(2,2),(3,2),(4,2),(5,2),(6,2),(7,2),(8,3);
    CREATE TABLE Signups(user_id);
    INSERT INTO Signups VALUES(1),(2),(3);
    CREATE TABLE Confirmations(user_id,action);
    INSERT INTO Confirmations VALUES(1,'confirmed'),(1,'timeout'),(2,'timeout');
    """)
    assert list(db.execute(case_175)) == [('a','b',None,None),('c','d','Chicago','IL')]
    assert list(db.execute(case_178)) == [(9,1),(9,1),(7,2)]
    assert list(db.execute(case_183)) == [('A',)]
    assert list(db.execute(case_185)) == [('X','a',9),('X','b',9),('X','c',8),('X','d',7),('Y','f',1)]
    assert list(db.execute(case_1193)) == [('2024-01','US',2,1,3,2),('2025-01','US',1,0,3,0)]
    assert list(db.execute(case_1321)) == [(7,14,2.0),(8,15,2.14)]
    assert list(db.execute(case_1934)) == [(1,0.5),(2,0),(3,0)]
    db.close()
