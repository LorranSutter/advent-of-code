import os

from utils.timer import timer

"""
Preprocessing:
- Nothing fancy, the map stays as a list of strings. We read it as grid[row][col], so a tree at (x, y) is
  grid[x][y] == "#".

Part 1:
- The key insight is that a square is fully decided by its top-left corner and its side length. So we visit every
  tree, treat it as a top-left corner, and try every side i that still fits inside the map.
- For each i, the other three corners are fixed, so we just check them:

      (x, y)     (x, y+i)
      (x+i, y)   (x+i, y+i)

- Since only the top-left corner starts the search, each square is counted exactly once, no deduplication needed.

Part 2:
- Same idea as part 1, but now the side can point in any direction. Instead of a side length i, we pick a vector
  (dx, dy) from the starting tree to its neighbouring corner, and rotate it by 90° to find the next one.
- The trick is making sure each square is counted only once. A square has 4 corners, and walking around it
  (always turning the same way) gives 4 side vectors, each one the previous rotated by 90°. Exactly one of those
  4 vectors has dx >= 0 and dy >= 1. So we only accept vectors in that quadrant, and the square is only found
  from the corner where that vector starts. Axis-aligned squares are the dx = 0 case, so part 1 is a subset.

- Rotating (dx, dy) by 90° gives (dy, -dx), and the fourth corner is the sum of both vectors:

      A = (x, y)
      B = A + (dx, dy)
      C = A + (dy, -dx)
      D = A + (dx + dy, dy - dx)

- For example, A = (0, 2) with (dx, dy) = (1, 2) gives B = (1, 4), C = (2, 1) and D = (3, 3):

      ..A..
      ....B
      .C...
      ...D.

- The loops can stop early because the corners only move further away: once x + dx + dy runs past the last row,
  a bigger dy won't help, and once y - dx < 0 the corner C is off the left edge, whatever dy is.
"""


def count_squares(grid: list[str], x: int, y: int, m: int, n: int) -> int:
    if grid[x][y] != "#":
        return 0

    squares = 0
    for i in range(1, n - y):
        if x + i >= m:
            break
        if (
            grid[x][y + i] == "#"
            and grid[x + i][y] == "#"
            and grid[x + i][y + i] == "#"
        ):
            squares += 1
    return squares


def count_squares_rotated(grid: list[str], x: int, y: int, m: int, n: int) -> int:
    if grid[x][y] != "#":
        return 0

    squares = 0
    for dx in range(m - x):
        for dy in range(1, n - y):
            if x + dx + dy >= m:
                break
            if y - dx < 0:
                break

            if (
                grid[x + dx][y + dy] == "#"
                and grid[x + dy][y - dx] == "#"
                and grid[x + dx + dy][y + dy - dx] == "#"
            ):
                squares += 1
    return squares


@timer
def part1():
    grid = parse_file("input.txt")
    m, n = len(grid), len(grid[0])

    squares = 0
    for i in range(m - 1):
        for j in range(n - 1):
            squares += count_squares(grid, i, j, m, n)

    print(f"Total squares: {squares}")


@timer
def part2():
    grid = parse_file("input.txt")
    m, n = len(grid), len(grid[0])

    squares = 0
    for i in range(m - 1):
        for j in range(n - 1):
            squares += count_squares_rotated(grid, i, j, m, n)

    print(f"Total squares: {squares}")


def parse_file(file_name: str) -> list[str]:
    script_dir = os.path.dirname(__file__)
    abs_file_path = os.path.join(script_dir, file_name)

    grid = []
    with open(abs_file_path, "r") as f:
        for line in f:
            grid.append(line.strip())
    return grid


part1()
part2()
