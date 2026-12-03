"""Fork with torch's OpenMP pool alive, then small (or large) float64 matmuls in the child."""

import concurrent.futures as cf
import multiprocessing as mp
import os
import sys

import torch


def small() -> int:
    a, b = torch.randn(500, 1, dtype=torch.float64), torch.randn(1, 1, dtype=torch.float64)
    x, y = torch.randn(21, 500, dtype=torch.float64), torch.randn(500, 1, dtype=torch.float64)
    for _ in range(10):
        float((a @ b).sum() + (x @ y).sum() + (a.T @ a).sum() + (x.T @ x[:, :1]).sum())
    return os.getpid()


def large() -> int:
    a = torch.randn(2000, 2000, dtype=torch.float64)
    float((a @ a).sum())
    return os.getpid()


if __name__ == "__main__":
    print("torch threads", torch.get_num_threads(), "| threads", len(os.listdir("/proc/self/task")))
    float(torch.randn(4_000_000).exp().sum())  # parallel_for: OpenMP pool in the parent
    print("threads after parent elementwise op", len(os.listdir("/proc/self/task")), flush=True)
    fn = {"small": small, "large": large}[sys.argv[1]]
    proc = mp.get_context("fork").Process(target=fn)
    proc.start()
    proc.join(45)
    if proc.is_alive():
        print(sys.argv[1], "CHILD HANG", flush=True)
        proc.kill()
        sys.exit(3)
    print(sys.argv[1], "child exit", proc.exitcode, flush=True)
