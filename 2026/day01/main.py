import os
import math
from typing import Tuple
from collections import Counter

from utils.timer import timer

"""
Part 1:
- The key insight is that we only care about how many times each ID shows up, not where it sits in the list. So we
  count them all and let the counter hand us the top three.
- `Counter.most_common(3)` returns the three (id, count) pairs with the highest counts. We keep just the IDs and
  multiply them together.

Part 2:
- Same counting as part 1, but this time we want the other end of the ranking.
- `Counter.most_common()` with no argument returns every pair sorted from most to least common, so the three least
  common IDs are simply the last three entries: slice with `[-3:]`, keep the IDs, multiply.
- Obs: this leans on the puzzle giving us a clear cut-off. If a tie straddled the boundary (say four IDs sharing the
  lowest count), which three we'd pick would depend on insertion order. The real input doesn't do that, so we're fine.
"""


@timer
def part1():
    ids = parse_file("input.txt")

    most_common = Counter(ids).most_common(3)
    product = math.prod([elem[0] for elem in most_common])

    print(f"Most common IDs result: {product}")


@timer
def part2():
    ids = parse_file("input.txt")

    least_common = Counter(ids).most_common()[-3:]
    product = math.prod([elem[0] for elem in least_common])

    print(f"Least common IDs result: {product}")


def parse_file(file_name: str) -> Tuple[str]:
    script_dir = os.path.dirname(__file__)
    abs_file_path = os.path.join(script_dir, file_name)

    ids = []
    with open(abs_file_path, "r") as f:
        for line in f:
            ids.append(int(line.strip()))
    return ids


part1()
part2()
