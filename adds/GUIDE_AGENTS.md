# 🎯 Hướng Dẫn Tạo và Chạy Agents với LNS2+RL

## 📦 Các Thành Phần Đã Có

### 1. **map_loader.py** - Module chính để đọc map
```python
from tools.map_loader import read_map_file, get_walkable_cells

# Đọc map
grid = read_map_file("Map/den312d_map3.map")

# Lấy các ô có thể đi (không phải '@')
walkable_cells = get_walkable_cells(grid)  # Returns: [(x1, y1), (x2, y2), ...]
```

### 2. **map_loader_interactive.py** - Sinh agents trong vùng walkable
```python
from tools.map_loader_interactive import generate_agents_from_walkable

# Sinh agents
agents = generate_agents_from_walkable(
    walkable_cells,
    n_agents=20,      # Số agents
    min_dist=10,      # Khoảng cách tối thiểu start-goal
    seed=42           # Random seed
)

# Format: [{"id": 0, "start": [x, y], "goal": [x, y]}, ...]
```

### 3. **demo_lns2_full.py** - Demo đầy đủ (KHUYẾN NGHỊ)
```bash
# Chạy demo hoàn chỉnh: Đọc map → Sinh agents → Chạy LNS2 → Visualization
python3 tools/demo_lns2_full.py --map den312d_map3.map --agents 20
```

## 🚀 Cách Sử Dụng

### Phương Án 1: Sử Dụng Demo Script (ĐƠN GIẢN NHẤT) ⭐

```bash
# 1. Test môi trường
python3 tools/test_environment.py

# 2. Chạy demo với 20 agents
python3 tools/demo_lns2_full.py --map den312d_map3.map --agents 20

# 3. Chạy với nhiều tùy chỉnh
python3 tools/demo_lns2_full.py \
  --map den312d_map3.map \
  --agents 30 \
  --min_dist 15 \
  --time_limit 60.0 \
  --animation_speed 5
```

**Xem chi tiết**: `tools/README_DEMO.md`

### Phương Án 2: Sử Dụng Trong Code Python

```python
#!/usr/bin/env python3
import sys
import os

# Setup path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.map_loader import read_map_file, get_walkable_cells
from tools.map_loader_interactive import (
    generate_agents_from_walkable,
    run_lns2_on_map,
    draw_map_with_agents
)

# 1. Đọc map
grid = read_map_file("Map/den312d_map3.map")

# 2. Lấy vùng walkable
walkable = get_walkable_cells(grid)
print(f"Số ô walkable: {len(walkable)}")

# 3. Sinh agents (chỉ trong vùng walkable)
agents = generate_agents_from_walkable(
    walkable,
    n_agents=20,
    min_dist=10,
    seed=42
)

print(f"Đã sinh {len(agents)} agents")
for agent in agents[:3]:  # In 3 agents đầu
    print(f"Agent {agent['id']}: Start{agent['start']} → Goal{agent['goal']}")

# 4. Chạy LNS2 (tìm paths không collision)
paths, success, num_collisions, makespan, runtime = run_lns2_on_map(
    grid, 
    agents,
    time_limit=30.0,
    local_agents=8
)

print(f"LNS2 kết quả: success={success}, makespan={makespan}, runtime={runtime:.2f}s")

# 5. Hiển thị visualization
draw_map_with_agents(grid, agents, paths=paths)
```

### Phương Án 3: Tạo Task Instances JSON

```bash
# Tạo 10 instances với 20 agents mỗi instance
python3 tools/generate_tasks.py \
  --map Map/den312d_map3.map \
  --agents 20 \
  --instances 10 \
  --min_dist 15 \
  --outdir tasks

# Kết quả: tasks/den312d_map3_n20_inst10/instance_0.json ... instance_9.json
```

Sau đó visualize:
```bash
python3 tools/visualize_lns2.py --task tasks/den312d_map3_n20_inst10/instance_0.json
```

## 🔑 Đảm Bảo Agents Trong Vùng Walkable

### Cách hệ thống đảm bảo:

1. **Khi sinh agents** (`generate_agents_from_walkable`):
   - Chỉ chọn start/goal từ danh sách `walkable_cells`
   - `walkable_cells` = CHỈ các ô có `grid[y][x] == '.'` (walkable)
   - KHÔNG bao gồm: `'@'` (obstacle), `'T'` (tree), `'S'` (swamp), `'W'` (water)
   - Đảm bảo start ≠ goal và không trùng nhau

2. **Khi chạy LNS2** (`run_lns2_on_map`):
   - LNS2 nhận obstacle map (0=walkable, 1=obstacle)
   - Thuật toán chỉ tìm paths trong vùng walkable
   - Đảm bảo không có collision

3. **Khi visualization** (`draw_map_with_agents`):
   - Validate paths trước khi vẽ
   - Filter các vị trí không hợp lệ

### Code minh họa:

```python
# Ví dụ về cấu trúc walkable_cells
walkable_cells = get_walkable_cells(grid)
# Returns: [(0, 5), (0, 6), (1, 5), ..., (431, 342)]
# CHỈ chứa các ô có grid[y][x] == '.' (walkable)
# KHÔNG chứa: '@' (obstacle), 'T' (tree), 'S' (swamp), 'W' (water)

# Khi sinh agents
for agent_id in range(n_agents):
    start = random.choice(walkable_cells)  # Chọn từ walkable (chỉ '.')
    goal = random.choice(walkable_cells)   # Chọn từ walkable (chỉ '.')
    
    # Kiểm tra khoảng cách
    dist = abs(start[0] - goal[0]) + abs(start[1] - goal[1])
    if dist >= min_dist and start != goal:
        # OK, tạo agent
        agents.append({
            "id": agent_id,
            "start": [start[0], start[1]],
            "goal": [goal[0], goal[1]]
        })
```

## 📊 Workflow Hoàn Chỉnh

```
┌─────────────────────────────────────────────────────┐
│                    1. CHUẨN BỊ                      │
├─────────────────────────────────────────────────────┤
│ - Có file .map trong thư mục Map/                   │
│ - Build LNS2 module (hoặc dùng --no_lns2)           │
│ - Install pygame, numpy, matplotlib                 │
└──────────────────────┬──────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────┐
│              2. SINH AGENTS TỰ ĐỘNG                 │
├─────────────────────────────────────────────────────┤
│ read_map_file() → grid                              │
│ get_walkable_cells(grid) → walkable_cells           │
│ generate_agents_from_walkable() → agents            │
│   ✓ Agents chỉ spawn trong walkable                 │
│   ✓ Đảm bảo start ≠ goal                            │
│   ✓ Đảm bảo min_dist requirement                    │
└──────────────────────┬──────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────┐
│          3. CHẠY THUẬT TOÁN LNS2+RL                 │
├─────────────────────────────────────────────────────┤
│ run_lns2_on_map() → paths                           │
│   ✓ Tìm paths không collision                       │
│   ✓ Agents chỉ di chuyển trong walkable            │
│   ✓ Optimization với time_limit                     │
└──────────────────────┬──────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────┐
│            4. VISUALIZATION                         │
├─────────────────────────────────────────────────────┤
│ draw_map_with_agents() → pygame animation           │
│   ✓ Hiển thị map với màu sắc                        │
│   ✓ Agents di chuyển theo paths                     │
│   ✓ Nhấn ESC để thoát                               │
└─────────────────────────────────────────────────────┘
```

## 💻 Ví Dụ Thực Tế

### Ví dụ 1: Quick test với 10 agents
```bash
python3 tools/demo_lns2_full.py --map den312d_map3.map --agents 10 --animation_speed 5
```

### Ví dụ 2: Test với nhiều agents
```bash
python3 tools/demo_lns2_full.py --map den520d_map4.map --agents 50 --time_limit 60 --min_dist 20
```

### Ví dụ 3: Chỉ xem agents (không chạy LNS2)
```bash
python3 tools/demo_lns2_full.py --map den312d_map3.map --agents 30 --no_lns2
```

### Ví dụ 4: Tạo và chạy tasks
```bash
# Tạo tasks
python3 tools/generate_tasks.py --map Map/den312d_map3.map --agents 25 --instances 5

# Visualize
python3 tools/visualize_lns2.py --task tasks/den312d_map3_n25_inst5/instance_0.json
```

## 🐛 Troubleshooting

### Lỗi: "Không đủ ô walkable"
```
Nguyên nhân: Map có quá ít ô walkable so với số agents
Giải pháp: Giảm --agents hoặc --min_dist
```

### Lỗi: "LNS2 module không có"
```
Nguyên nhân: Chưa build LNS2
Giải pháp 1: Build LNS2 (cd lns2/build && cmake .. && make)
Giải pháp 2: Chạy với --no_lns2 (chỉ xem agents)
```

### Lỗi: "pygame not found"
```
Giải pháp: pip install pygame
```

## 📚 Tài Liệu Thêm

- `tools/README_DEMO.md` - Hướng dẫn chi tiết demo script
- `tools/map_loader.py` - Source code đọc map
- `tools/map_loader_interactive.py` - Source code sinh agents và LNS2
- `tools/visualize_lns2.py` - Source code visualization

## ✅ Checklist

- [ ] Test môi trường: `python3 tools/test_environment.py`
- [ ] Chạy demo nhỏ: `python3 tools/demo_lns2_full.py --agents 10`
- [ ] Tăng số agents: `python3 tools/demo_lns2_full.py --agents 30`
- [ ] Thử các map khác nhau
- [ ] Tạo task instances nếu cần lưu trữ

---

**Lưu ý quan trọng**: Agents luôn được đảm bảo spawn và di chuyển TRONG vùng walkable nhờ:
1. `get_walkable_cells()` CHỈ trả về ô có `grid[y][x] == '.'` (walkable)
   - KHÔNG bao gồm: `'@'`, `'T'`, `'S'`, `'W'`
2. `generate_agents_from_walkable()` chỉ chọn từ walkable_cells
3. `run_lns2_on_map()` nhận obstacle map (chỉ `'.'` là 0, còn lại là 1) và chỉ tìm paths trong walkable
