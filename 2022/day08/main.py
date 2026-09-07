import os
from typing import List

from utils.timer import timer

"""
Part 1:
- Brute forcing this by checking, for every tree, all the trees between it and each edge would be
  O(n^3) over the whole grid. There's a nicer way: sweep across each row and column once per
  direction, keeping a running maximum of the heights seen so far. A tree is visible from a
  direction exactly when it's taller than everything before it - which is the same thing as being
  taller than the running max, so the running max is all we ever need to remember.
- All the border trees are visible by definition (nothing blocks them from the edge), so we count
  them directly as the grid's perimeter (2*m + 2*n - 4) and only sweep the interior. Any interior
  tree found visible from any of the four sweeps goes into a set, since the same tree can be picked
  up more than once (e.g. visible from both the top and the right), and we only want to count it
  once.

  Here's that sweep applied to row 25512 (grid row index 1), moving left to right:

    j:            0    1    2    3    4
    height:       2    5    5    1    2
    left_max*:    -    2    5    5    -
    visible:      -    yes  no   no   -

    (* left_max is the running max of everything strictly to the left, before this tree is compared)

- left_max starts at the left edge (2) and only ever climbs as we move right. At j=1 the tree (5) is
  taller than left_max, so it's visible, and left_max becomes 5. At j=2 the tree is also 5, which is
  not taller than the new left_max - so even though it matches its neighbor's height, it's blocked by
  it. Because left_max never decreases, every tree only needs one comparison, not a full look back
  down the row.

Part 2:
- Unlike part 1, the running-max trick doesn't directly help here, since we need the exact stopping
  distance in each direction rather than just a yes/no for visibility. So this part is a direct
  simulation of the rule as written: for each interior tree, walk outward in each of the four
  directions, counting trees as we go, and stop as soon as we hit one that's the same height or
  taller (that blocking tree still counts). Multiplying the four counts gives the scenic score, and
  we just keep the max over every tree in the grid.
"""


@timer
def part1():
    trees = parse_file("input.txt")
    m, n = len(trees), len(trees[0])
    visible = set()

    for i in range(1, m - 1):
        left_max = trees[i][0]
        for j in range(1, n - 1):
            if trees[i][j] > left_max:
                visible.add((i, j))
            left_max = max(left_max, trees[i][j])

    for i in range(1, m - 1):
        right_max = trees[i][-1]
        for j in range(n - 2, 0, -1):
            if trees[i][j] > right_max:
                visible.add((i, j))
            right_max = max(right_max, trees[i][j])

    for j in range(1, n - 1):
        top_max = trees[0][j]
        for i in range(1, m - 1):
            if trees[i][j] > top_max:
                visible.add((i, j))
            top_max = max(top_max, trees[i][j])

    for j in range(1, n - 1):
        bottom_max = trees[-1][j]
        for i in range(m - 2, -1, -1):
            if trees[i][j] > bottom_max:
                visible.add((i, j))
            bottom_max = max(bottom_max, trees[i][j])

    visible_edge = 2 * m + 2 * n - 4
    print(f"Visible trees: {visible_edge + len(visible)}")


@timer
def part2():
    trees = parse_file("input.txt")
    m, n = len(trees), len(trees[0])

    max_score = 0
    for i in range(1, m - 1):
        for j in range(1, n - 1):
            tree = trees[i][j]
            left = right = up = down = 0

            for c in range(j - 1, -1, -1):
                left += 1
                if trees[i][c] >= tree:
                    break
            for c in range(j + 1, n):
                right += 1
                if trees[i][c] >= tree:
                    break
            for r in range(i - 1, -1, -1):
                up += 1
                if trees[r][j] >= tree:
                    break
            for r in range(i + 1, m):
                down += 1
                if trees[r][j] >= tree:
                    break

            max_score = max(max_score, left * right * up * down)

    print(f"Highest scenic score: {max_score}")


def parse_file(file_name: str) -> List[List[int]]:
    script_dir = os.path.dirname(__file__)
    abs_file_path = os.path.join(script_dir, file_name)

    trees = []
    with open(abs_file_path, "r") as f:
        for line in f:
            trees.append(list(map(int, line.strip())))
    return trees


part1()
part2()
