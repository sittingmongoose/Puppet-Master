import json
import os
import shutil
import tempfile
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from queue import SimpleQueue

import pm_ea_admission_mode as admission_mode


CAUGHT = 'KILLED'
MISSED = 'SURVIVED'
BROKEN_COPY = 'BROKEN COPY'
CHECKER_REFUSED = 1
CHECK_THAT_RAISED = 'RAISED'


@contextmanager
def own_folder(scratch, name):
    scratch = Path(scratch).resolve()
    scratch.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f'{name}-', dir=scratch) as made:
        yield Path(made)


def first_failure(said):
    try:
        report = json.loads(said)
    except ValueError:
        return None
    return report.get('first_failure') or next(iter(report.get('failures', ())), None)


def verdict(maker_exit, checker_exit, refusal):
    if maker_exit == 0 and checker_exit == 0:
        return MISSED
    refused = maker_exit == 0 and checker_exit == CHECKER_REFUSED and refusal is not None
    return CAUGHT if refused and CHECK_THAT_RAISED not in json.dumps(refusal, default=str) else BROKEN_COPY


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
