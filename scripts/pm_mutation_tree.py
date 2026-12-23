import os
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from queue import SimpleQueue

import pm_ea_admission_mode as admission_mode


def linked_tree(tree, repo, own_prefixes, copies):
    tree, repo = Path(tree), Path(repo)
    if tree.exists():
        shutil.rmtree(tree)
    (tree / 'scripts').mkdir(parents=True)
    for name in ('Plans', 'reports'):
        os.symlink(repo / name, tree / name)
    for path in sorted((repo / 'scripts').iterdir()):
        if path.is_file() and not path.name.startswith(tuple(own_prefixes)):
            shutil.copy2(path, tree / 'scripts' / path.name)
    for relative in copies:
        shutil.copyfile(repo / relative, tree / relative)
    admission_mode.git_backed_tree(tree, repo)


def map_in_trees(trees, items, work):
    free = SimpleQueue()
    for tree in trees:
        free.put(tree)

    def one(item):
        tree = free.get()
        try:
            return work(tree, item)
        finally:
            free.put(tree)

    with ThreadPoolExecutor(max_workers=len(trees)) as pool:
        yield from pool.map(one, items)
