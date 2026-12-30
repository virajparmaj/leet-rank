# Fintech + Quant solve order

[Open the importance ranking](importance.md) · [Project home](../README.md)

Work through the blocks in order. Each starts from a familiar operation or a solved prerequisite, adds a variation, then asks you to check what you can explain and reproduce. The sequence assumes you already use Python, SQL, and pandas, and it uses the same 250 problems as the importance ranking.

## Adapt the order as you go

1. **If you can solve it cold**, explain the invariant, give the time and space cost where applicable, and test two edge cases. Mark it done and advance. For familiar SQL or pandas basics, a quick cold solve is enough.
2. **If you need a hint**, finish the solve, write the missing idea in a sentence, and retry the problem cold in your next session. Continue with independent problems while the retry is pending.
3. **If you cannot get started**, return to the closest earlier problem that uses the same operation. Retry once you can explain the connection. If you are blocked on a capstone, move to the next independent block and come back.
4. **At each checkpoint**, pick one earlier SQL problem and one earlier Python problem and solve them from scratch a week after first seeing them. Use the importance rank when two independent retries are competing for time.

Treat the check under each block as a quick self-test. For example, practice #35 before #981, #175 and #178 before #1164 or #185, and #643 and #739 before #239. Use the Importance rank column to find the original relevance of a problem.

| Solve position | Checkpoint | Easy / Medium / Hard |
|---:|---|---:|
| 52 | Joins, dates, and running aggregates · through block 5 | 31 / 20 / 1 |
| 103 | Ranking, windows, and sampling · through block 10 | 37 / 57 / 9 |
| 154 | Search, intervals, graphs, and state · through block 15 | 44 / 97 / 13 |
| 200 | Main target · through block 20 | 47 / 132 / 21 |
| 250 | Stretch target · through block 25 | 55 / 161 / 34 |

At the main target, transfer the techniques to two short exercises. Replay card authorizations with delayed dispute labels at fixed review capacity. Then run a walk-forward signal backtest with release-time joins, costs, and a simple baseline.

## Block 1 · Keys, duplicates, and nulls

**Positions 1–10.** Explain which fields identify an entity and how the output changes when keys repeat or values are missing.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 1 | [217. Contains Duplicate](https://leetcode.com/problems/contains-duplicate/) | Easy | 37 |
| 2 | [242. Valid Anagram](https://leetcode.com/problems/valid-anagram/) | Easy | 70 |
| 3 | [49. Group Anagrams](https://leetcode.com/problems/group-anagrams/) | Medium | 77 |
| 4 | [219. Contains Duplicate II](https://leetcode.com/problems/contains-duplicate-ii/) | Easy | 35 |
| 5 | [2882. Drop Duplicate Rows](https://leetcode.com/problems/drop-duplicate-rows/) | Easy | 55 |
| 6 | [2883. Drop Missing Data](https://leetcode.com/problems/drop-missing-data/) | Easy | 56 |
| 7 | [2887. Fill Missing Data](https://leetcode.com/problems/fill-missing-data/) | Easy | 54 |
| 8 | [2888. Reshape Data: Concatenate](https://leetcode.com/problems/reshape-data-concatenate/) | Easy | 69 |
| 9 | [2890. Reshape Data: Melt](https://leetcode.com/problems/reshape-data-melt/) | Easy | 25 |
| 10 | [2889. Reshape Data: Pivot](https://leetcode.com/problems/reshape-data-pivot/) | Easy | 27 |

## Block 2 · SQL joins and grouped counts

**Positions 11–22.** Predict which rows survive an inner join, a left join, and an anti-join before running the query.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 11 | [175. Combine Two Tables](https://leetcode.com/problems/combine-two-tables/) | Easy | 20 |
| 12 | [584. Find Customer Referee](https://leetcode.com/problems/find-customer-referee/) | Easy | 83 |
| 13 | [577. Employee Bonus](https://leetcode.com/problems/employee-bonus/) | Easy | 82 |
| 14 | [183. Customers Who Never Order](https://leetcode.com/problems/customers-who-never-order/) | Easy | 18 |
| 15 | [182. Duplicate Emails](https://leetcode.com/problems/duplicate-emails/) | Easy | 36 |
| 16 | [196. Delete Duplicate Emails](https://leetcode.com/problems/delete-duplicate-emails/) | Easy | 34 |
| 17 | [181. Employees Earning More Than Their Managers](https://leetcode.com/problems/employees-earning-more-than-their-managers/) | Easy | 75 |
| 18 | [570. Managers with at Least 5 Direct Reports](https://leetcode.com/problems/managers-with-at-least-5-direct-reports/) | Medium | 81 |
| 19 | [607. Sales Person](https://leetcode.com/problems/sales-person/) | Easy | 40 |
| 20 | [608. Tree Node](https://leetcode.com/problems/tree-node/) | Medium | 86 |
| 21 | [1045. Customers Who Bought All Products](https://leetcode.com/problems/customers-who-bought-all-products/) | Medium | 41 |
| 22 | [585. Investments in 2016](https://leetcode.com/problems/investments-in-2016/) | Medium | 84 |

## Block 3 · Dates and point-in-time lookup

**Positions 23–34.** Check a missing match, an exact cutoff, and two records for the same key with different timestamps.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 23 | [35. Search Insert Position](https://leetcode.com/problems/search-insert-position/) | Easy | 30 |
| 24 | [278. First Bad Version](https://leetcode.com/problems/first-bad-version/) | Easy | 133 |
| 25 | [374. Guess Number Higher or Lower](https://leetcode.com/problems/guess-number-higher-or-lower/) | Easy | 134 |
| 26 | [981. Time Based Key-Value Store](https://leetcode.com/problems/time-based-key-value-store/) | Medium | 1 |
| 27 | [511. Game Play Analysis I](https://leetcode.com/problems/game-play-analysis-i/) | Easy | 80 |
| 28 | [197. Rising Temperature](https://leetcode.com/problems/rising-temperature/) | Easy | 28 |
| 29 | [1251. Average Selling Price](https://leetcode.com/problems/average-selling-price/) | Easy | 15 |
| 30 | [1070. Product Sales Analysis III](https://leetcode.com/problems/product-sales-analysis-iii/) | Medium | 44 |
| 31 | [178. Rank Scores](https://leetcode.com/problems/rank-scores/) | Medium | 17 |
| 32 | [1164. Product Price at a Given Date](https://leetcode.com/problems/product-price-at-a-given-date/) | Medium | 2 |
| 33 | [1348. Tweet Counts Per Frequency](https://leetcode.com/problems/tweet-counts-per-frequency/) | Medium | 145 |
| 34 | [1158. Market Analysis I](https://leetcode.com/problems/market-analysis-i/) | Medium | 87 |

## Block 4 · SQL rates and cohorts

**Positions 35–40.** State the unit of observation, numerator, denominator, and treatment of missing or excluded rows.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 35 | [1193. Monthly Transactions I](https://leetcode.com/problems/monthly-transactions-i/) | Medium | 4 |
| 36 | [1934. Confirmation Rate](https://leetcode.com/problems/confirmation-rate/) | Medium | 12 |
| 37 | [1174. Immediate Food Delivery II](https://leetcode.com/problems/immediate-food-delivery-ii/) | Medium | 29 |
| 38 | [550. Game Play Analysis IV](https://leetcode.com/problems/game-play-analysis-iv/) | Medium | 16 |
| 39 | [1141. User Activity for the Past 30 Days I](https://leetcode.com/problems/user-activity-for-the-past-30-days-i/) | Easy | 50 |
| 40 | [262. Trips and Users](https://leetcode.com/problems/trips-and-users/) | Hard | 7 |

## Block 5 · Prefix sums and fixed windows

**Positions 41–52.** Check both window endpoints. For weighted sampling, explain how the prefix sums partition the possible draws.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 41 | [303. Range Sum Query - Immutable](https://leetcode.com/problems/range-sum-query-immutable/) | Easy | 11 |
| 42 | [2485. Find the Pivot Integer](https://leetcode.com/problems/find-the-pivot-integer/) | Easy | 220 |
| 43 | [121. Best Time to Buy and Sell Stock](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/) | Easy | 76 |
| 44 | [53. Maximum Subarray](https://leetcode.com/problems/maximum-subarray/) | Medium | 45 |
| 45 | [238. Product of Array Except Self](https://leetcode.com/problems/product-of-array-except-self/) | Medium | 79 |
| 46 | [3364. Minimum Positive Sum Subarray](https://leetcode.com/problems/minimum-positive-sum-subarray/) | Easy | 217 |
| 47 | [643. Maximum Average Subarray I](https://leetcode.com/problems/maximum-average-subarray-i/) | Easy | 21 |
| 48 | [2269. Find the K-Beauty of a Number](https://leetcode.com/problems/find-the-k-beauty-of-a-number/) | Easy | 169 |
| 49 | [1456. Maximum Number of Vowels in a Substring of Given Length](https://leetcode.com/problems/maximum-number-of-vowels-in-a-substring-of-given-length/) | Medium | 172 |
| 50 | [933. Number of Recent Calls](https://leetcode.com/problems/number-of-recent-calls/) | Easy | 22 |
| 51 | [1093. Statistics from a Large Sample](https://leetcode.com/problems/statistics-from-a-large-sample/) | Medium | 8 |
| 52 | [528. Random Pick with Weight](https://leetcode.com/problems/random-pick-with-weight/) | Medium | 10 |

## Block 6 · Variable windows and prefix counts

**Positions 53–63.** Explain when moving the left boundary is safe and when negative values require a different method.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 53 | [3. Longest Substring Without Repeating Characters](https://leetcode.com/problems/longest-substring-without-repeating-characters/) | Medium | 71 |
| 54 | [209. Minimum Size Subarray Sum](https://leetcode.com/problems/minimum-size-subarray-sum/) | Medium | 48 |
| 55 | [713. Subarray Product Less Than K](https://leetcode.com/problems/subarray-product-less-than-k/) | Medium | 198 |
| 56 | [1004. Max Consecutive Ones III](https://leetcode.com/problems/max-consecutive-ones-iii/) | Medium | 64 |
| 57 | [1208. Get Equal Substrings Within Budget](https://leetcode.com/problems/get-equal-substrings-within-budget/) | Medium | 193 |
| 58 | [1234. Replace the Substring for Balanced String](https://leetcode.com/problems/replace-the-substring-for-balanced-string/) | Medium | 171 |
| 59 | [2024. Maximize the Confusion of an Exam](https://leetcode.com/problems/maximize-the-confusion-of-an-exam/) | Medium | 194 |
| 60 | [560. Subarray Sum Equals K](https://leetcode.com/problems/subarray-sum-equals-k/) | Medium | 47 |
| 61 | [1248. Count Number of Nice Subarrays](https://leetcode.com/problems/count-number-of-nice-subarrays/) | Medium | 200 |
| 62 | [1658. Minimum Operations to Reduce X to Zero](https://leetcode.com/problems/minimum-operations-to-reduce-x-to-zero/) | Medium | 196 |
| 63 | [76. Minimum Window Substring](https://leetcode.com/problems/minimum-window-substring/) | Hard | 61 |

## Block 7 · Rankings, heaps, and running medians

**Positions 64–73.** Specify a tie rule and explain what the heap contains after every update.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 64 | [506. Relative Ranks](https://leetcode.com/problems/relative-ranks/) | Easy | 111 |
| 65 | [1464. Maximum Product of Two Elements in an Array](https://leetcode.com/problems/maximum-product-of-two-elements-in-an-array/) | Easy | 113 |
| 66 | [215. Kth Largest Element in an Array](https://leetcode.com/problems/kth-largest-element-in-an-array/) | Medium | 6 |
| 67 | [703. Kth Largest Element in a Stream](https://leetcode.com/problems/kth-largest-element-in-a-stream/) | Easy | 31 |
| 68 | [347. Top K Frequent Elements](https://leetcode.com/problems/top-k-frequent-elements/) | Medium | 32 |
| 69 | [692. Top K Frequent Words](https://leetcode.com/problems/top-k-frequent-words/) | Medium | 51 |
| 70 | [973. K Closest Points to Origin](https://leetcode.com/problems/k-closest-points-to-origin/) | Medium | 63 |
| 71 | [2099. Find Subsequence of Length K With the Largest Sum](https://leetcode.com/problems/find-subsequence-of-length-k-with-the-largest-sum/) | Easy | 129 |
| 72 | [373. Find K Pairs with Smallest Sums](https://leetcode.com/problems/find-k-pairs-with-smallest-sums/) | Medium | 137 |
| 73 | [295. Find Median from Data Stream](https://leetcode.com/problems/find-median-from-data-stream/) | Hard | 13 |

## Block 8 · SQL ranking and rolling reports

**Positions 74–83.** Use a tiny dataset with ties and missing dates to check ranking, cumulative totals, and consecutive rows.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 74 | [184. Department Highest Salary](https://leetcode.com/problems/department-highest-salary/) | Medium | 39 |
| 75 | [185. Department Top Three Salaries](https://leetcode.com/problems/department-top-three-salaries/) | Hard | 3 |
| 76 | [602. Friend Requests II: Who Has the Most Friends](https://leetcode.com/problems/friend-requests-ii-who-has-the-most-friends/) | Medium | 59 |
| 77 | [1341. Movie Rating](https://leetcode.com/problems/movie-rating/) | Medium | 53 |
| 78 | [1393. Capital Gain/Loss](https://leetcode.com/problems/capital-gainloss/) | Medium | 88 |
| 79 | [1907. Count Salary Categories](https://leetcode.com/problems/count-salary-categories/) | Medium | 89 |
| 80 | [1204. Last Person to Fit in the Bus](https://leetcode.com/problems/last-person-to-fit-in-the-bus/) | Medium | 46 |
| 81 | [1321. Restaurant Growth](https://leetcode.com/problems/restaurant-growth/) | Medium | 5 |
| 82 | [180. Consecutive Numbers](https://leetcode.com/problems/consecutive-numbers/) | Medium | 43 |
| 83 | [601. Human Traffic of Stadium](https://leetcode.com/problems/human-traffic-of-stadium/) | Hard | 14 |

## Block 9 · Stacks and monotone windows

**Positions 84–95.** Trace what each stack or deque entry represents and when it expires.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 84 | [225. Implement Stack using Queues](https://leetcode.com/problems/implement-stack-using-queues/) | Easy | 235 |
| 85 | [1381. Design a Stack With Increment Operation](https://leetcode.com/problems/design-a-stack-with-increment-operation/) | Medium | 245 |
| 86 | [1472. Design Browser History](https://leetcode.com/problems/design-browser-history/) | Medium | 246 |
| 87 | [227. Basic Calculator II](https://leetcode.com/problems/basic-calculator-ii/) | Medium | 248 |
| 88 | [739. Daily Temperatures](https://leetcode.com/problems/daily-temperatures/) | Medium | 57 |
| 89 | [901. Online Stock Span](https://leetcode.com/problems/online-stock-span/) | Medium | 244 |
| 90 | [239. Sliding Window Maximum](https://leetcode.com/problems/sliding-window-maximum/) | Hard | 9 |
| 91 | [1438. Longest Continuous Subarray With Absolute Diff Less Than or Equal to Limit](https://leetcode.com/problems/longest-continuous-subarray-with-absolute-diff-less-than-or-equal-to-limit/) | Medium | 135 |
| 92 | [2762. Continuous Subarrays](https://leetcode.com/problems/continuous-subarrays/) | Medium | 136 |
| 93 | [862. Shortest Subarray with Sum at Least K](https://leetcode.com/problems/shortest-subarray-with-sum-at-least-k/) | Hard | 160 |
| 94 | [3318. Find X-Sum of All K-Long Subarrays I](https://leetcode.com/problems/find-x-sum-of-all-k-long-subarrays-i/) | Easy | 124 |
| 95 | [480. Sliding Window Median](https://leetcode.com/problems/sliding-window-median/) | Hard | 122 |

## Block 10 · Sampling and distribution summaries

**Positions 96–103.** For a small input, derive the probability of each result and use simulation to check the derivation.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 96 | [384. Shuffle an Array](https://leetcode.com/problems/shuffle-an-array/) | Medium | 19 |
| 97 | [398. Random Pick Index](https://leetcode.com/problems/random-pick-index/) | Medium | 33 |
| 98 | [380. Insert Delete GetRandom O(1)](https://leetcode.com/problems/insert-delete-getrandom-o1/) | Medium | 38 |
| 99 | [470. Implement Rand10() Using Rand7()](https://leetcode.com/problems/implement-rand10-using-rand7/) | Medium | 73 |
| 100 | [478. Generate Random Point in a Circle](https://leetcode.com/problems/generate-random-point-in-a-circle/) | Medium | 228 |
| 101 | [497. Random Point in Non-overlapping Rectangles](https://leetcode.com/problems/random-point-in-non-overlapping-rectangles/) | Medium | 211 |
| 102 | [519. Random Flip Matrix](https://leetcode.com/problems/random-flip-matrix/) | Medium | 191 |
| 103 | [710. Random Pick with Blacklist](https://leetcode.com/problems/random-pick-with-blacklist/) | Hard | 159 |

## Block 11 · Intervals and range coverage

**Positions 104–112.** Write expected answers for touching intervals, complete overlap, and an uncovered point.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 104 | [56. Merge Intervals](https://leetcode.com/problems/merge-intervals/) | Medium | 26 |
| 105 | [57. Insert Interval](https://leetcode.com/problems/insert-interval/) | Medium | 52 |
| 106 | [435. Non-overlapping Intervals](https://leetcode.com/problems/non-overlapping-intervals/) | Medium | 66 |
| 107 | [729. My Calendar I](https://leetcode.com/problems/my-calendar-i/) | Medium | 190 |
| 108 | [1851. Minimum Interval to Include Each Query](https://leetcode.com/problems/minimum-interval-to-include-each-query/) | Hard | 120 |
| 109 | [715. Range Module](https://leetcode.com/problems/range-module/) | Hard | 108 |
| 110 | [2276. Count Integers in Intervals](https://leetcode.com/problems/count-integers-in-intervals/) | Hard | 109 |
| 111 | [2250. Count Number of Rectangles Containing Each Point](https://leetcode.com/problems/count-number-of-rectangles-containing-each-point/) | Medium | 186 |
| 112 | [2080. Range Frequency Queries](https://leetcode.com/problems/range-frequency-queries/) | Medium | 189 |

## Block 12 · Components and dependencies

**Positions 113–119.** Explain when you need connected components and when edge direction requires a different invariant.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 113 | [997. Find the Town Judge](https://leetcode.com/problems/find-the-town-judge/) | Easy | 242 |
| 114 | [200. Number of Islands](https://leetcode.com/problems/number-of-islands/) | Medium | 78 |
| 115 | [547. Number of Provinces](https://leetcode.com/problems/number-of-provinces/) | Medium | 74 |
| 116 | [721. Accounts Merge](https://leetcode.com/problems/accounts-merge/) | Medium | 24 |
| 117 | [207. Course Schedule](https://leetcode.com/problems/course-schedule/) | Medium | 67 |
| 118 | [3608. Minimum Time for K Connected Components](https://leetcode.com/problems/minimum-time-for-k-connected-components/) | Medium | 212 |
| 119 | [3613. Minimize Maximum Component Cost](https://leetcode.com/problems/minimize-maximum-component-cost/) | Medium | 213 |

## Block 13 · Sorting and two pointers

**Positions 120–130.** Name the property sorting exposes and show why advancing a pointer cannot skip an answer.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 120 | [88. Merge Sorted Array](https://leetcode.com/problems/merge-sorted-array/) | Easy | 58 |
| 121 | [349. Intersection of Two Arrays](https://leetcode.com/problems/intersection-of-two-arrays/) | Easy | 232 |
| 122 | [532. K-diff Pairs in an Array](https://leetcode.com/problems/k-diff-pairs-in-an-array/) | Medium | 234 |
| 123 | [658. Find K Closest Elements](https://leetcode.com/problems/find-k-closest-elements/) | Medium | 195 |
| 124 | [2165. Smallest Value of the Rearranged Number](https://leetcode.com/problems/smallest-value-of-the-rearranged-number/) | Medium | 117 |
| 125 | [869. Reordered Power of 2](https://leetcode.com/problems/reordered-power-of-2/) | Medium | 177 |
| 126 | [2231. Largest Number After Digit Swaps by Parity](https://leetcode.com/problems/largest-number-after-digit-swaps-by-parity/) | Easy | 98 |
| 127 | [2729. Check if The Number is Fascinating](https://leetcode.com/problems/check-if-the-number-is-fascinating/) | Easy | 183 |
| 128 | [786. K-th Smallest Prime Fraction](https://leetcode.com/problems/k-th-smallest-prime-fraction/) | Medium | 218 |
| 129 | [3890. Integers With Multiple Sum of Two Cubes](https://leetcode.com/problems/integers-with-multiple-sum-of-two-cubes/) | Medium | 178 |
| 130 | [3896. Minimum Operations to Transform Array into Alternating Prime](https://leetcode.com/problems/minimum-operations-to-transform-array-into-alternating-prime/) | Medium | 231 |

## Block 14 · Binary search and changing thresholds

**Positions 131–141.** Write the monotone decision predicate where applicable and test the answer immediately below and above your result.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 131 | [875. Koko Eating Bananas](https://leetcode.com/problems/koko-eating-bananas/) | Medium | 72 |
| 132 | [1201. Ugly Number III](https://leetcode.com/problems/ugly-number-iii/) | Medium | 153 |
| 133 | [1954. Minimum Garden Perimeter to Collect Enough Apples](https://leetcode.com/problems/minimum-garden-perimeter-to-collect-enough-apples/) | Medium | 154 |
| 134 | [400. Nth Digit](https://leetcode.com/problems/nth-digit/) | Medium | 150 |
| 135 | [754. Reach a Number](https://leetcode.com/problems/reach-a-number/) | Medium | 152 |
| 136 | [4. Median of Two Sorted Arrays](https://leetcode.com/problems/median-of-two-sorted-arrays/) | Hard | 62 |
| 137 | [1984. Minimum Difference Between Highest and Lowest of K Scores](https://leetcode.com/problems/minimum-difference-between-highest-and-lowest-of-k-scores/) | Easy | 142 |
| 138 | [2779. Maximum Beauty of an Array After Applying Operation](https://leetcode.com/problems/maximum-beauty-of-an-array-after-applying-operation/) | Medium | 140 |
| 139 | [3634. Minimum Removals to Balance Array](https://leetcode.com/problems/minimum-removals-to-balance-array/) | Medium | 141 |
| 140 | [1040. Moving Stones Until Consecutive II](https://leetcode.com/problems/moving-stones-until-consecutive-ii/) | Medium | 146 |
| 141 | [3346. Maximum Frequency of an Element After Performing Operations I](https://leetcode.com/problems/maximum-frequency-of-an-element-after-performing-operations-i/) | Medium | 185 |

## Block 15 · Event streams and mutable state

**Positions 142–154.** Trace interleaved reads and updates with duplicate keys and stale records.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 142 | [1656. Design an Ordered Stream](https://leetcode.com/problems/design-an-ordered-stream/) | Easy | 170 |
| 143 | [2526. Find Consecutive Integers from a Data Stream](https://leetcode.com/problems/find-consecutive-integers-from-a-data-stream/) | Medium | 144 |
| 144 | [2671. Frequency Tracker](https://leetcode.com/problems/frequency-tracker/) | Medium | 128 |
| 145 | [146. LRU Cache](https://leetcode.com/problems/lru-cache/) | Medium | 60 |
| 146 | [2043. Simple Bank System](https://leetcode.com/problems/simple-bank-system/) | Medium | 65 |
| 147 | [2349. Design a Number Container System](https://leetcode.com/problems/design-a-number-container-system/) | Medium | 104 |
| 148 | [3092. Most Frequent IDs](https://leetcode.com/problems/most-frequent-ids/) | Medium | 148 |
| 149 | [2034. Stock Price Fluctuation](https://leetcode.com/problems/stock-price-fluctuation/) | Medium | 107 |
| 150 | [2353. Design a Food Rating System](https://leetcode.com/problems/design-a-food-rating-system/) | Medium | 168 |
| 151 | [1352. Product of the Last K Numbers](https://leetcode.com/problems/product-of-the-last-k-numbers/) | Medium | 192 |
| 152 | [2424. Longest Uploaded Prefix](https://leetcode.com/problems/longest-uploaded-prefix/) | Medium | 126 |
| 153 | [3508. Implement Router](https://leetcode.com/problems/implement-router/) | Medium | 179 |
| 154 | [1169. Invalid Transactions](https://leetcode.com/problems/invalid-transactions/) | Medium | 49 |

## Block 16 · Scheduling and resource allocation

**Positions 155–166.** Explain which state changes at a tie, a release, or a simultaneous arrival.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 155 | [1845. Seat Reservation Manager](https://leetcode.com/problems/seat-reservation-manager/) | Medium | 100 |
| 156 | [2336. Smallest Number in Infinite Set](https://leetcode.com/problems/smallest-number-in-infinite-set/) | Medium | 103 |
| 157 | [1942. The Number of the Smallest Unoccupied Chair](https://leetcode.com/problems/the-number-of-the-smallest-unoccupied-chair/) | Medium | 147 |
| 158 | [1834. Single-Threaded CPU](https://leetcode.com/problems/single-threaded-cpu/) | Medium | 114 |
| 159 | [855. Exam Room](https://leetcode.com/problems/exam-room/) | Medium | 99 |
| 160 | [3408. Design Task Manager](https://leetcode.com/problems/design-task-manager/) | Medium | 105 |
| 161 | [3885. Design Event Manager](https://leetcode.com/problems/design-event-manager/) | Medium | 131 |
| 162 | [3815. Design Auction System](https://leetcode.com/problems/design-auction-system/) | Medium | 106 |
| 163 | [3829. Design Ride Sharing System](https://leetcode.com/problems/design-ride-sharing-system/) | Medium | 119 |
| 164 | [2102. Sequentially Ordinal Rank Tracker](https://leetcode.com/problems/sequentially-ordinal-rank-tracker/) | Hard | 101 |
| 165 | [1172. Dinner Plate Stacks](https://leetcode.com/problems/dinner-plate-stacks/) | Hard | 210 |
| 166 | [2286. Booking Concert Tickets in Groups](https://leetcode.com/problems/booking-concert-tickets-in-groups/) | Hard | 110 |

## Block 17 · Mixed data and reporting checks

**Positions 167–177.** Solve these as mixed practice and identify the grouping key, time cutoff, or ordering rule before choosing a method.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 167 | [2891. Method Chaining](https://leetcode.com/problems/method-chaining/) | Easy | 68 |
| 168 | [3220. Odd and Even Transactions](https://leetcode.com/problems/odd-and-even-transactions/) | Medium | 90 |
| 169 | [3421. Find Students Who Improved](https://leetcode.com/problems/find-students-who-improved/) | Medium | 92 |
| 170 | [3374. First Letter Capitalization II](https://leetcode.com/problems/first-letter-capitalization-ii/) | Hard | 91 |
| 171 | [3451. Find Invalid IP Addresses](https://leetcode.com/problems/find-invalid-ip-addresses/) | Hard | 93 |
| 172 | [1424. Diagonal Traverse II](https://leetcode.com/problems/diagonal-traverse-ii/) | Medium | 112 |
| 173 | [2342. Max Sum of a Pair With Equal Sum of Digits](https://leetcode.com/problems/max-sum-of-a-pair-with-equal-sum-of-digits/) | Medium | 130 |
| 174 | [2456. Most Popular Video Creator](https://leetcode.com/problems/most-popular-video-creator/) | Medium | 162 |
| 175 | [2512. Reward Top K Students](https://leetcode.com/problems/reward-top-k-students/) | Medium | 163 |
| 176 | [3478. Choose K Elements With Maximum Sum](https://leetcode.com/problems/choose-k-elements-with-maximum-sum/) | Medium | 116 |
| 177 | [3694. Distinct Points Reachable After Substring Removal](https://leetcode.com/problems/distinct-points-reachable-after-substring-removal/) | Medium | 199 |

## Block 18 · Probability and dynamic programming

**Positions 178–189.** Define the state and transition in words, then verify the base cases and compute a small example by hand.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 178 | [1025. Divisor Game](https://leetcode.com/problems/divisor-game/) | Easy | 247 |
| 179 | [2900. Longest Unequal Adjacent Groups Subsequence I](https://leetcode.com/problems/longest-unequal-adjacent-groups-subsequence-i/) | Easy | 250 |
| 180 | [264. Ugly Number II](https://leetcode.com/problems/ugly-number-ii/) | Medium | 209 |
| 181 | [688. Knight Probability in Chessboard](https://leetcode.com/problems/knight-probability-in-chessboard/) | Medium | 42 |
| 182 | [1227. Airplane Seat Assignment Probability](https://leetcode.com/problems/airplane-seat-assignment-probability/) | Medium | 239 |
| 183 | [808. Soup Servings](https://leetcode.com/problems/soup-servings/) | Medium | 238 |
| 184 | [837. New 21 Game](https://leetcode.com/problems/new-21-game/) | Medium | 23 |
| 185 | [1696. Jump Game VI](https://leetcode.com/problems/jump-game-vi/) | Medium | 222 |
| 186 | [2944. Minimum Number of Coins for Fruits](https://leetcode.com/problems/minimum-number-of-coins-for-fruits/) | Medium | 223 |
| 187 | [1477. Find Two Non-overlapping Sub-arrays Each With Target Sum](https://leetcode.com/problems/find-two-non-overlapping-sub-arrays-each-with-target-sum/) | Medium | 224 |
| 188 | [2054. Two Best Non-Overlapping Events](https://leetcode.com/problems/two-best-non-overlapping-events/) | Medium | 203 |
| 189 | [2008. Maximum Earnings From Taxi](https://leetcode.com/problems/maximum-earnings-from-taxi/) | Medium | 225 |

## Block 19 · Weighted graphs and expanded state

**Positions 190–196.** State what makes two visits to the same node equivalent and when the graph needs extra state.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 190 | [1514. Path with Maximum Probability](https://leetcode.com/problems/path-with-maximum-probability/) | Medium | 214 |
| 191 | [2662. Minimum Cost of a Path With Special Roads](https://leetcode.com/problems/minimum-cost-of-a-path-with-special-roads/) | Medium | 215 |
| 192 | [3650. Minimum Cost Path with Edge Reversals](https://leetcode.com/problems/minimum-cost-path-with-edge-reversals/) | Medium | 166 |
| 193 | [3604. Minimum Time to Reach Destination in Directed Graph](https://leetcode.com/problems/minimum-time-to-reach-destination-in-directed-graph/) | Medium | 165 |
| 194 | [2642. Design Graph With Shortest Path Calculator](https://leetcode.com/problems/design-graph-with-shortest-path-calculator/) | Hard | 132 |
| 195 | [3377. Digit Operations to Make Two Integers Equal](https://leetcode.com/problems/digit-operations-to-make-two-integers-equal/) | Medium | 167 |
| 196 | [3970. Shortest Path With At Most K Consecutive Identical Characters](https://leetcode.com/problems/shortest-path-with-at-most-k-consecutive-identical-characters/) | Medium | 205 |

## Block 20 · Mixed capstones

**Positions 197–200.** Choose the technique from the constraints and defend the invariant and complexity without relying on the block labels.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 197 | [2747. Count Zero Request Servers](https://leetcode.com/problems/count-zero-request-servers/) | Medium | 157 |
| 198 | [3170. Lexicographically Minimum String After Removing Stars](https://leetcode.com/problems/lexicographically-minimum-string-after-removing-stars/) | Medium | 243 |
| 199 | [1825. Finding MK Average](https://leetcode.com/problems/finding-mk-average/) | Hard | 102 |
| 200 | [3505. Minimum Operations to Make Elements Within K Subarrays Equal](https://leetcode.com/problems/minimum-operations-to-make-elements-within-k-subarrays-equal/) | Hard | 201 |

## Block 21 · Stretch SQL and versioned data

**Positions 201–209.** Test group cardinality in SQL and replay reads against older versions of the state.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 201 | [586. Customer Placing the Largest Number of Orders](https://leetcode.com/problems/customer-placing-the-largest-number-of-orders/) | Easy | 85 |
| 202 | [3475. DNA Pattern Recognition](https://leetcode.com/problems/dna-pattern-recognition/) | Medium | 94 |
| 203 | [3497. Analyze Subscription Conversion](https://leetcode.com/problems/analyze-subscription-conversion/) | Medium | 96 |
| 204 | [3521. Find Product Recommendation Pairs](https://leetcode.com/problems/find-product-recommendation-pairs/) | Medium | 97 |
| 205 | [3482. Analyze Organization Hierarchy](https://leetcode.com/problems/analyze-organization-hierarchy/) | Hard | 95 |
| 206 | [911. Online Election](https://leetcode.com/problems/online-election/) | Medium | 187 |
| 207 | [1146. Snapshot Array](https://leetcode.com/problems/snapshot-array/) | Medium | 188 |
| 208 | [3709. Design Exam Scores Tracker](https://leetcode.com/problems/design-exam-scores-tracker/) | Medium | 207 |
| 209 | [1622. Fancy Sequence](https://leetcode.com/problems/fancy-sequence/) | Hard | 121 |

## Block 22 · Stretch windows and order statistics

**Positions 210–219.** Compare a direct solution on tiny inputs with the optimized version and explain what breaks when the window changes.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 210 | [2379. Minimum Recolors to Get K Consecutive Black Blocks](https://leetcode.com/problems/minimum-recolors-to-get-k-consecutive-black-blocks/) | Easy | 174 |
| 211 | [1839. Longest Substring Of All Vowels in Order](https://leetcode.com/problems/longest-substring-of-all-vowels-in-order/) | Medium | 173 |
| 212 | [2730. Find the Longest Semi-Repetitive Substring](https://leetcode.com/problems/find-the-longest-semi-repetitive-substring/) | Medium | 175 |
| 213 | [2904. Shortest and Lexicographically Smallest Beautiful String](https://leetcode.com/problems/shortest-and-lexicographically-smallest-beautiful-string/) | Medium | 176 |
| 214 | [567. Permutation in String](https://leetcode.com/problems/permutation-in-string/) | Medium | 237 |
| 215 | [930. Binary Subarrays With Sum](https://leetcode.com/problems/binary-subarrays-with-sum/) | Medium | 208 |
| 216 | [2398. Maximum Number of Robots Within Budget](https://leetcode.com/problems/maximum-number-of-robots-within-budget/) | Hard | 161 |
| 217 | [3321. Find X-Sum of All K-Long Subarrays II](https://leetcode.com/problems/find-x-sum-of-all-k-long-subarrays-ii/) | Hard | 125 |
| 218 | [3013. Divide an Array Into Subarrays With Minimum Cost II](https://leetcode.com/problems/divide-an-array-into-subarrays-with-minimum-cost-ii/) | Hard | 123 |
| 219 | [2386. Find the K-Sum of an Array](https://leetcode.com/problems/find-the-k-sum-of-an-array/) | Hard | 115 |

## Block 23 · Stretch search, counting, and sampling

**Positions 220–232.** Decide whether to use sorting, a hash map, or a monotone predicate before writing code.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 220 | [69. Sqrt(x)](https://leetcode.com/problems/sqrtx/) | Easy | 149 |
| 221 | [3536. Maximum Product of Two Digits](https://leetcode.com/problems/maximum-product-of-two-digits/) | Easy | 118 |
| 222 | [3945. Digit Frequency Score](https://leetcode.com/problems/digit-frequency-score/) | Easy | 184 |
| 223 | [350. Intersection of Two Arrays II](https://leetcode.com/problems/intersection-of-two-arrays-ii/) | Easy | 233 |
| 224 | [451. Sort Characters By Frequency](https://leetcode.com/problems/sort-characters-by-frequency/) | Medium | 180 |
| 225 | [970. Powerful Integers](https://leetcode.com/problems/powerful-integers/) | Medium | 181 |
| 226 | [1015. Smallest Integer Divisible by K](https://leetcode.com/problems/smallest-integer-divisible-by-k/) | Medium | 182 |
| 227 | [382. Linked List Random Node](https://leetcode.com/problems/linked-list-random-node/) | Medium | 241 |
| 228 | [381. Insert Delete GetRandom O(1) - Duplicates allowed](https://leetcode.com/problems/insert-delete-getrandom-o1-duplicates-allowed/) | Hard | 164 |
| 229 | [2513. Minimize the Maximum of Two Arrays](https://leetcode.com/problems/minimize-the-maximum-of-two-arrays/) | Medium | 155 |
| 230 | [3733. Minimum Time to Complete All Deliveries](https://leetcode.com/problems/minimum-time-to-complete-all-deliveries/) | Medium | 156 |
| 231 | [483. Smallest Good Base](https://leetcode.com/problems/smallest-good-base/) | Hard | 151 |
| 232 | [2344. Minimum Deletions to Make Array Divisible](https://leetcode.com/problems/minimum-deletions-to-make-array-divisible/) | Hard | 127 |

## Block 24 · Stretch intervals, graphs, and queues

**Positions 233–243.** Trace ties, increasing and decreasing event times, and a small case where a greedy choice fails.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 233 | [232. Implement Queue using Stacks](https://leetcode.com/problems/implement-queue-using-stacks/) | Easy | 236 |
| 234 | [341. Flatten Nested List Iterator](https://leetcode.com/problems/flatten-nested-list-iterator/) | Medium | 249 |
| 235 | [406. Queue Reconstruction by Height](https://leetcode.com/problems/queue-reconstruction-by-height/) | Medium | 197 |
| 236 | [731. My Calendar II](https://leetcode.com/problems/my-calendar-ii/) | Medium | 206 |
| 237 | [352. Data Stream as Disjoint Intervals](https://leetcode.com/problems/data-stream-as-disjoint-intervals/) | Hard | 158 |
| 238 | [218. The Skyline Problem](https://leetcode.com/problems/the-skyline-problem/) | Hard | 143 |
| 239 | [2285. Maximum Total Importance of Roads](https://leetcode.com/problems/maximum-total-importance-of-roads/) | Medium | 219 |
| 240 | [2948. Make Lexicographically Smallest Array by Swapping Elements](https://leetcode.com/problems/make-lexicographically-smallest-array-by-swapping-elements/) | Medium | 221 |
| 241 | [3112. Minimum Time to Visit Disappearing Nodes](https://leetcode.com/problems/minimum-time-to-visit-disappearing-nodes/) | Medium | 216 |
| 242 | [1882. Process Tasks Using Servers](https://leetcode.com/problems/process-tasks-using-servers/) | Medium | 138 |
| 243 | [3275. K-th Nearest Obstacle Queries](https://leetcode.com/problems/k-th-nearest-obstacle-queries/) | Medium | 139 |

## Block 25 · Stretch prefix sums and recurrences

**Positions 244–250.** Derive the recurrence or query from a direct solution and show what information each optimization preserves.

| Position | Problem | Difficulty | Importance rank |
|---:|---|---|---:|
| 244 | [1588. Sum of All Odd Length Subarrays](https://leetcode.com/problems/sum-of-all-odd-length-subarrays/) | Easy | 229 |
| 245 | [2602. Minimum Operations to Make All Array Elements Equal](https://leetcode.com/problems/minimum-operations-to-make-all-array-elements-equal/) | Medium | 202 |
| 246 | [1508. Range Sum of Sorted Subarray Sums](https://leetcode.com/problems/range-sum-of-sorted-subarray-sums/) | Medium | 240 |
| 247 | [2501. Longest Square Streak in an Array](https://leetcode.com/problems/longest-square-streak-in-an-array/) | Medium | 226 |
| 248 | [2830. Maximize the Profit as the Salesman](https://leetcode.com/problems/maximize-the-profit-as-the-salesman/) | Medium | 227 |
| 249 | [1425. Constrained Subsequence Sum](https://leetcode.com/problems/constrained-subsequence-sum/) | Hard | 204 |
| 250 | [2454. Next Greater Element IV](https://leetcode.com/problems/next-greater-element-iv/) | Hard | 230 |
