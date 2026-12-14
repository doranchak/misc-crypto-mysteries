"""Quick probe of the separate 1898-99 colon-format number notices (headings 2./5./3.):
Caesar-type readings (n+s, s-n mod 26) per notice, and a joint mono-sub SA run is done separately.
Prints only the best score per notice and whether it beats a shuffled-null maximum."""
import math, string, random
NOT = {
 '18980702-2': "20 16 7 : 2 21 : 20 22 17 : 6 4 19 : 21 14 : 7 16 13",
 '18980917-5': "24 : 19 25 6 : 17 9 . 24 25 9 . 13 17 20 : 26 : 13 18 23 13 .",
 '18981016-2': "5 10 : 14 : 4 6 . 18 : 21 22 . 2 : 17 : 14 6 . 7 2 10 : 21 : 20 16 22 7 :",
 '18981022-2': "6 4 16 22 21 6 , 20 22 17 19 : 17 19 10 6 19 6 . 6 4 19 10 .",
 '18990223-3': "18 14 7 23 20 7 . 3 24 : 22 : 22 3 . 5 10 7 20 11 22 : 21 17 23",
}
FR = dict(zip(string.ascii_lowercase, [7.6,0.9,3.3,3.7,14.7,1.1,0.9,0.7,7.5,0.6,0.05,5.5,3.0,7.1,5.8,2.5,1.4,6.7,7.9,7.2,6.3,1.6,0.05,0.4,0.3,0.1]))
A = string.ascii_lowercase
def best(nums):
    b = -1e9
    for d in (1, -1):
        for s in range(26):
            sc = sum(math.log(FR[A[(d*n+s) % 26]]/100) for n in nums) / len(nums)
            b = max(b, sc)
    return b
rng = random.Random(5)
for k, t in (NOT.items() if __name__ == '__main__' else []):
    nums = [int(x) for x in t.replace(':', ' ').replace('.', ' ').replace(',', ' ').split()]
    real = best(nums)
    nulls = [best([rng.randint(1, 26) for _ in nums]) for _ in range(200)]
    print(k, len(nums), 'tokens; best Caesar-type per-letter logp', round(real, 3), '| random-null 95th pct', round(sorted(nulls)[189], 3))
