import os

import torch


def _threads() -> int:
    return len(os.listdir("/proc/self/task"))


def pytest_configure(config):
    if os.environ.get("WARM"):
        a = torch.randn(3000, 3000, dtype=torch.float64)
        (a @ a).sum()
    print(f"\nthreads after configure: {_threads()}, torch threads {torch.get_num_threads()}", flush=True)


def pytest_runtest_setup(item):
    print(f"\n{item.name}: threads before {_threads()}", flush=True)
