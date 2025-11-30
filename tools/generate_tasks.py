#!/usr/bin/env python3
# generate_tasks.py
"""
Tạo tập task cho LNS2+RL từ file .map.
Ghi ra folder tasks/<map_basename> chứa nhiều file JSON (một file = 1 instance).
"""

import os
import json
import random
import argparse
from math import sqrt

def read_map_file(path):
    with open(path, 'r') as f:
        lines = [ln.rstrip('\n') for ln in f if ln.strip('\n')!='']
    # tìm "map"
    map_idx = None
    for i,l in enumerate(lines):
        if l.strip() == "map":
            map_idx = i
            break
    if map_idx is None:
        raise ValueError("Không tìm thấy dòng 'map' trong file")
    header = lines[:map_idx]
    grid_lines = lines[map_idx+1:]
    height = int([l for l in header if l.startswith("height")][0].split()[1])
    width = int([l for l in header if l.startswith("width")][0].split()[1])
    grid = [list(row) for row in grid_lines[:height]]
    if len(grid) != height or any(len(row)!=width for row in grid):
        # cảnh báo nhưng không block
        print("Warning: kích thước grid khác header (height/width)")
    return grid, width, height

def get_walkable_cells(grid):
    walkable = []
    for y,row in enumerate(grid):
        for x,ch in enumerate(row):
            if ch == '.' or ch == 'S' or ch == 'G':  # treat '.' (or S/G) as free
                walkable.append((x,y))
    return walkable

def dist(a,b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])  # manhattan

def generate_instance(grid, width, height, n_agents=10, min_dist=20, commodity_types=None, seed=None):
    if seed is not None:
        random.seed(seed)
    walkable = get_walkable_cells(grid)
    if len(walkable) < 2*n_agents:
        raise RuntimeError("Không đủ ô trống để sinh nhiều agents; giảm n_agents")
    agents = []
    used = set()
    tries = 0
    max_tries = n_agents * 200
    for aid in range(n_agents):
        ok = False
        while not ok and tries < max_tries:
            tries += 1
            s = random.choice(walkable)
            g = random.choice(walkable)
            if s == g: continue
            if s in used or g in used: continue
            if dist(s,g) < min_dist: continue
            # accept
            used.add(s); used.add(g)
            commodity = None
            if commodity_types:
                commodity = random.choice(commodity_types)
            agents.append({"id": aid, "start": [s[0], s[1]], "goal": [g[0], g[1]], "commodity": commodity})
            ok = True
        if not ok:
            raise RuntimeError(f"Không tạo được agent {aid}, thử giảm min_dist hoặc n_agents")
    return agents

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--map", required=True, help="đường dẫn tới file .map (trong WSL)")
    parser.add_argument("--outdir", default="tasks", help="thư mục lưu task set (relative repo)")
    parser.add_argument("--instances", type=int, default=1, help="số instance (mỗi instance 1 file JSON)")
    parser.add_argument("--agents", type=int, default=10, help="số agents mỗi instance")
    parser.add_argument("--min_dist", type=int, default=20, help="khoảng tối thiểu start-goal (manhattan)")
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--commodity_types", type=str, default="A,B", help="danh sách types, dấu phẩy")
    args = parser.parse_args()

    grid, w, h = read_map_file(args.map)
    base = os.path.splitext(os.path.basename(args.map))[0]
    taskset_dir = os.path.join(args.outdir, f"{base}_n{args.agents}_inst{args.instances}")
    os.makedirs(taskset_dir, exist_ok=True)
    commodity_types = [c for c in args.commodity_types.split(",")] if args.commodity_types else None

    for i in range(args.instances):
        s = None if args.seed is None else args.seed + i
        agents = generate_instance(grid, w, h, n_agents=args.agents, min_dist=args.min_dist, commodity_types=commodity_types, seed=s)
        inst = {
            "map_file": args.map,   # đường dẫn tương đối/absolute trong WSL
            "width": w,
            "height": h,
            "agents": agents,
            "params": {"time_horizon": 1000}
        }
        fname = os.path.join(taskset_dir, f"instance_{i}.json")
        with open(fname, "w") as f:
            json.dump(inst, f, indent=2)
        print("Wrote", fname)
    print("Taskset created at", taskset_dir)

if __name__ == "__main__":
    main()
