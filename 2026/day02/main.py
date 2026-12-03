import os
from typing import Tuple
from itertools import cycle
from collections import Counter

from utils.timer import timer

"""
Part 1:
- The trick is to write the waypoints cycle as "oygbvr", with the r at the end instead of the start. The robot starts
  on r, so the next waypoint it can see is o. This way we don't have to treat the initial case.
- Then it's a direct simulation: for each color in the program, we keep pulling waypoints from the cycle until we hit
  that color, counting one step per waypoint. The cycle iterator remembers where the robot stopped, so the next
  instruction picks up from there.

Part 2:
- The key insight is that we don't have to keep iterating over each letter like in part 1. Order doesn't matter for
  the program anymore, only how many times each color shows up, and that is the reason for the Counter.
- From any color, the furthest next color is itself (distance 6). So once the robot is on a color, all of its
  remaining copies cost 6 each, and we can add them all at once: (count - 1) * 6.
- The only real travel is the first hop to a new color. We visit the colors in the order "rvbgyo", which is the
  best order when starting from r: each color is the furthest one still available from the previous one. Colors
  that don't appear in the program are skipped, and the cycle simply keeps going from where the robot is.
- Here's the rybryb example from the puzzle (counts are r=2, y=2, b=2):

      r: travel 6 (first r) + 1 * 6 (second r)  = 12
      b: travel 4 (r -> b)  + 1 * 6 (second b)  = 10
      y: travel 4 (b -> y)  + 1 * 6 (second y)  = 10
                                           total = 32
"""


@timer
def part1():
    program = parse_file("input.txt")

    waypoints = cycle("oygbvr")

    total_distance = 0
    for color in program:
        travel = 1
        while next(waypoints) != color:
            travel += 1
        total_distance += travel

    print(f"Total distance: {total_distance}")


@timer
def part2():
    program = parse_file("input.txt")

    program = Counter(program)

    waypoints = cycle("oygbvr")
    optimal_waypoints = "rvbgyo"

    total_distance = 0
    for color in optimal_waypoints:
        if color not in program:
            continue

        travel = 1
        while next(waypoints) != color:
            travel += 1
        total_distance += travel + (program[color] - 1) * 6

    print(f"Total distance: {total_distance}")


def parse_file(file_name: str) -> Tuple[str]:
    script_dir = os.path.dirname(__file__)
    abs_file_path = os.path.join(script_dir, file_name)

    program = []
    with open(abs_file_path, "r") as f:
        program = f.read().strip()
    return program


part1()
part2()
