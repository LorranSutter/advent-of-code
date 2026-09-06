import os
from typing import Dict, List, Tuple
from collections import defaultdict
from dataclasses import dataclass

from utils.timer import timer

"""
Preprocessing:
- The input is a transcript of a shell session — `$ cd x`, `$ ls`, and the lines that `ls` printed —
  and we have to rebuild the directory tree from it before we can measure anything. `parse_commands`
  walks the log line by line while keeping a `current` pointer into a tree of `TreeNode`s.
- Every line is split on spaces and falls into one of these shapes:
      `$ cd ..`     move `current` out to its parent
      `$ cd /`      jump `current` back to the root
      `$ cd <name>` step `current` into that child (creating it first if we've never seen it)
      `$ ls`        nothing to do — the listing lines that follow are handled on their own
      `dir <name>`  an `ls` result: make sure `current` has a child by that name, but don't move into it
      `<size> <name>` an `ls` result: attach a file of that size to `current`
- With well-formed input we only ever `cd` into directories we've already listed, the "create on dir" 
  branch is what actually builds the tree.

Part 1:
- We need the total size of every directory, counting everything nested underneath it.
  `calculate_directories_size` does this in a single post-order DFS: each call returns the node's own
  files plus the sum of what its children return, and records that running total in `dirs` on the way
  back up.
- The key detail is that `dirs` is keyed by `node.__hash__()` (object identity), not by directory name.
  Directory names repeat all over a filesystem, so name keys would merge unrelated directories:
      - / (dir)
        - a (dir)
          - a (dir)             <- a different directory that also happens to be named "a"
            - f (file, size=10)
          - g (file, size=20)
  Keying by identity gives every node its own entry, and the puzzle's "count files more than once"
  then falls out for free — a file nested three deep is added into three separate directory totals.
- Once every directory's total is known, part 1 is just: sum the ones that are <= 100000.

Part 2:
- Same size map as part 1. The largest entry is always `/`, since it contains every file, so
  `sizes[-1]` is the total used space.
- Free space right now is `total_space - total_space_used`. Deleting a directory of size `s` raises
  that to `free + s`, and we want the smallest `s` where `free + s >= unused_space_needed`. Sorting
  the sizes ascending and taking the first one that clears the bar gives exactly that.
- Walked with the example: used = 48381165, so free = 70000000 - 48381165 = 21618835, and we still
  need 30000000 - 21618835 = 8381165 more. The smallest directory total that is >= 8381165 is d, at
  24933642.
"""


@dataclass
class File:
    size: int
    name: str


class TreeNode:
    def __init__(
        self,
        dir_name: str = None,
        parent: "TreeNode" = None,
        sub_dirs: List["TreeNode"] = None,
        files: List[File] = None,
    ):
        self.dir_name = dir_name
        self.parent = parent
        self.sub_dirs = dict()
        self.files = files if files else []

        if sub_dirs is not None:
            for d in sub_dirs:
                self.sub_dirs[d.dir_name] = d

    def __str__(self):
        dirs = " ".join(d for d in self.sub_dirs.keys())
        parent = self.parent.dir_name if self.parent else ""
        files = " ".join(f"{f.size} {f.name}" for f in self.files)
        return f"Name: {self.dir_name} Parent: {parent} Dirs: {dirs} Files: {files}"

    def add_sub_dir(self, node: "TreeNode"):
        self.sub_dirs[node.dir_name] = node

    def add_file(self, file: File):
        self.files.append(file)

    def get_sub_dir(self, dir: str) -> "TreeNode":
        if dir in self.sub_dirs.keys():
            return self.sub_dirs[dir]
        return None

    def in_sub_dirs(self, dir: str) -> bool:
        return dir in self.sub_dirs.keys()

    def sum_files_size(self):
        return sum(f.size for f in self.files)


@timer
def part1():
    commands = parse_file("input.txt")
    max_size = 100000

    root = parse_commands(commands)

    dir_sizes = calculate_directories_size(root)

    total = 0
    for size in dir_sizes.values():
        if size <= max_size:
            total += size

    print(f"Total size: {total}")


@timer
def part2():
    commands = parse_file("input.txt")
    total_space = 70000000
    unused_space_needed = 30000000

    root = parse_commands(commands)

    dir_sizes = calculate_directories_size(root)
    sizes = sorted(dir_sizes.values())
    total_space_used = sizes[-1]

    smallest_dir = 0
    for size in sizes:
        if total_space - total_space_used + size >= unused_space_needed:
            smallest_dir = size
            break

    print(f"Smallest directory size: {smallest_dir}")


def parse_commands(commands: Tuple[str]) -> TreeNode:
    root = TreeNode("/")
    current = root
    for cmd in commands:
        cmd = cmd.split(" ")
        if cmd[0] == "$":
            if cmd[1] == "ls":
                # Nothing to do here — the listing lines come next and are handled by the branches below.
                continue
            if cmd[2] == "..":
                current = current.parent
            elif cmd[2] == "/":
                # `$ cd /` — jump straight back to the root.
                current = root
            else:
                current = current.get_sub_dir(cmd[2])
        elif cmd[0] == "dir":
            # `dir <name>` from an `ls` listing — register the child directory but stay where we are.
            if not current.in_sub_dirs(cmd[1]):
                new_node = TreeNode(cmd[1], current)
                current.add_sub_dir(new_node)
        else:
            # `<size> <name>` from an `ls` listing — attach the file to the current directory.
            current.add_file(File(int(cmd[0]), cmd[1]))

    return root


def calculate_directories_size(root: TreeNode) -> Dict[str, int]:
    dirs = defaultdict(int)

    def dfs(node: TreeNode) -> int:
        nonlocal dirs
        if node is None:
            return 0

        h = node.__hash__()
        dirs[h] += node.sum_files_size()
        for sub_dir in node.sub_dirs.values():
            dirs[h] += dfs(sub_dir)

        return dirs[h]

    dfs(root)
    return dirs


def parse_file(file_name: str) -> Tuple[str]:
    script_dir = os.path.dirname(__file__)
    abs_file_path = os.path.join(script_dir, file_name)

    commands = []
    with open(abs_file_path, "r") as f:
        commands = tuple(f.read().split("\n"))
    return commands


part1()
part2()
