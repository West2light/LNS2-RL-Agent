# 📊 LNS2+RL - INPUT & OUTPUT SPECIFICATION

## 🔷 TỔNG QUAN

LNS2+RL (Large Neighborhood Search 2 + Reinforcement Learning) là thuật toán giải quyết bài toán Multi-Agent Path Finding (MAPF) với khả năng tối ưu hóa paths cho nhiều agents di chuyển đồng thời trên map mà không xảy ra collision.

---

## 📥 INPUT

### 1. **Obstacle Map** (Bản đồ chướng ngại vật)

**Format**: 2D list of integers
```python
obs_map = [
    [1, 1, 1, 1, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 1, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 1, 1, 1, 1]
]
```

**Ý nghĩa**:
- `0`: Walkable cell (ô có thể đi)
- `1`: Obstacle cell (ô chướng ngại vật)

**Nguồn**: Chuyển đổi từ grid map bằng hàm `grid_to_obstacle_map()`
```python
def grid_to_obstacle_map(grid):
    obs_map = []
    for row in grid:
        obs_row = []
        for cell in row:
            # CHỈ '.' là walkable (0), còn lại là obstacle (1)
            obs_row.append(0 if cell == '.' else 1)
        obs_map.append(obs_row)
    return obs_map
```

**Ràng buộc**:
- Kích thước: `height × width`
- Phải nhất quán với start/goal positions

---

### 2. **Start Positions** (Vị trí xuất phát)

**Format**: List of tuples `(row, col)` tương ứng với `(y, x)`
```python
start_poss = [
    (1, 1),  # Agent 0 starts at row=1, col=1
    (1, 3),  # Agent 1 starts at row=1, col=3
    (3, 1),  # Agent 2 starts at row=3, col=1
]
```

**Ý nghĩa**:
- Mỗi tuple là vị trí xuất phát của một agent
- `start_poss[i]` = vị trí xuất phát của agent `i`

**Ràng buộc**:
- Số lượng = số agents
- Mỗi vị trí phải là walkable: `obs_map[row][col] == 0`
- Không có 2 agents cùng start position
- `0 ≤ row < height` và `0 ≤ col < width`

---

### 3. **Goal Positions** (Vị trí đích)

**Format**: List of tuples `(row, col)` tương ứng với `(y, x)`
```python
goal_poss = [
    (3, 3),  # Agent 0's goal at row=3, col=3
    (3, 1),  # Agent 1's goal at row=3, col=1
    (1, 3),  # Agent 2's goal at row=1, col=3
]
```

**Ý nghĩa**:
- Mỗi tuple là vị trí đích của một agent
- `goal_poss[i]` = vị trí đích của agent `i`

**Ràng buộc**:
- Số lượng = số agents
- Mỗi vị trí phải là walkable: `obs_map[row][col] == 0`
- `goal_poss[i] ≠ start_poss[i]` (đích khác xuất phát)
- `0 ≤ row < height` và `0 ≤ col < width`

---

### 4. **Số Agents** (Number of Agents)

**Format**: Integer
```python
num_agents = 20
```

**Ý nghĩa**: Tổng số agents cần tìm paths

**Ràng buộc**:
- `num_agents ≥ 1`
- `num_agents = len(start_poss) = len(goal_poss)`

---

### 5. **Kích Thước Map** (Map Dimensions)

**Format**: Two integers
```python
width = 432
height = 343
```

**Ý nghĩa**:
- `width`: Số cột của map
- `height`: Số hàng của map

**Ràng buộc**:
- `width, height ≥ 1`
- Phải khớp với kích thước `obs_map`

---

### 6. **Random Seed**

**Format**: Integer
```python
seed = 1234
```

**Ý nghĩa**: Seed cho random number generator để đảm bảo reproducibility

**Ràng buộc**: Có thể là bất kỳ integer nào

---

### 7. **Time Limit**

**Format**: Float (seconds)
```python
time_limit = 30.0
```

**Ý nghĩa**: Thời gian tối đa (giây) cho phép thuật toán chạy

**Ràng buộc**:
- `time_limit > 0`
- Khuyến nghị: 30-120 giây tùy vào độ phức tạp

---

### 8. **Local Agents** (Số agents replan mỗi iteration)

**Format**: Integer
```python
local_agents = 8
```

**Ý nghĩa**: Số agents được chọn để replan trong mỗi iteration của LNS2

**Ràng buộc**:
- `1 ≤ local_agents ≤ num_agents`
- Khuyến nghị: 5-15 để cân bằng giữa tốc độ và chất lượng

---

## 📤 OUTPUT

### 1. **Paths** (Đường đi của agents)

**Format**: List of lists of tuples `[(row, col), ...]`
```python
paths = [
    [(1, 1), (1, 2), (2, 2), (3, 2), (3, 3)],  # Path of agent 0
    [(1, 3), (2, 3), (3, 3), (3, 2), (3, 1)],  # Path of agent 1
    [(3, 1), (2, 1), (1, 1), (1, 2), (1, 3)],  # Path of agent 2
]
```

**Ý nghĩa**:
- `paths[i]` = đường đi của agent `i`
- `paths[i][t]` = vị trí của agent `i` tại timestep `t`
- `paths[i][0]` = `start_poss[i]` (vị trí xuất phát)
- `paths[i][-1]` = `goal_poss[i]` (vị trí đích)

**Đặc tính**:
- Mỗi bước chỉ di chuyển 1 ô (hoặc đứng yên)
- Không có collision: Không có 2 agents ở cùng vị trí tại cùng timestep
- Không có edge collision: Không có 2 agents hoán đổi vị trí
- Tất cả vị trí đều là walkable

**Độ dài paths**:
- Các paths có thể có độ dài khác nhau
- Agent đến đích sớm sẽ đứng yên tại goal

---

### 2. **Success** (Trạng thái thành công)

**Format**: Boolean
```python
success = True  # hoặc False
```

**Ý nghĩa**:
- `True`: Tìm được solution (có thể không optimal)
- `False`: Không tìm được solution trong time_limit

---

### 3. **Number of Collisions**

**Format**: Integer
```python
num_collisions = 0
```

**Ý nghĩa**: Số lượng collisions còn lại trong solution

**Giá trị**:
- `0`: Solution hoàn hảo, không có collision
- `> 0`: Có collision (solution không hợp lệ)

**Lưu ý**: LNS2 thường đảm bảo `num_collisions = 0`

---

### 4. **Makespan**

**Format**: Integer (timesteps)
```python
makespan = 108
```

**Ý nghĩa**: Thời gian để agent chậm nhất đến đích

**Công thức**:
```python
makespan = max(len(path) for path in paths)
```

**Mục tiêu**: Minimize makespan (tối ưu hóa)

---

### 5. **Runtime**

**Format**: Float (seconds)
```python
runtime = 2.145
```

**Ý nghĩa**: Thời gian thực tế thuật toán chạy (giây)

**Ràng buộc**: `runtime ≤ time_limit`

---

## 🔄 LUỒNG DỮ LIỆU ĐẦY ĐỦ

### Input Processing
```python
# Bước 1: Đọc map
grid = read_map_file("Map/den312d_map3.map")

# Bước 2: Lấy walkable cells
walkable_cells = get_walkable_cells(grid)

# Bước 3: Sinh agents
agents = generate_agents_from_walkable(
    walkable_cells, 
    n_agents=20, 
    min_dist=10
)

# Bước 4: Chuyển đổi sang format LNS2
obs_map = grid_to_obstacle_map(grid)
start_poss = [(agent['start'][1], agent['start'][0]) for agent in agents]  # (y, x)
goal_poss = [(agent['goal'][1], agent['goal'][0]) for agent in agents]    # (y, x)
height = len(grid)
width = len(grid[0])
num_agents = len(agents)
```

### LNS2 Execution
```python
from lns2.build import my_lns2

# Tạo LNS2 instance
lns2_model = my_lns2.MyLns2(
    seed=1234,
    obs_map=obs_map,
    start_poss=start_poss,
    goal_poss=goal_poss,
    num_agents=num_agents,
    width=width,
    height=height
)

# Chạy LNS2
lns2_model.set_time_limit(30.0)
lns2_model.set_local_agents(8)
result = lns2_model.find_paths()
```

### Output Processing
```python
# Lấy kết quả
success = result["success"]
num_collisions = result["num_collisions"]
makespan = result["makespan"]
runtime = result["runtime"]
paths = result["paths"]  # List of paths

# Validate output
assert success == True
assert num_collisions == 0
assert len(paths) == num_agents
for i, path in enumerate(paths):
    assert path[0] == start_poss[i]
    assert path[-1] == goal_poss[i]
```

---

## 📋 VÍ DỤ CỤ THỂ

### Ví dụ 1: Map nhỏ, 3 agents

**Input**:
```python
obs_map = [
    [1, 1, 1, 1, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 1, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 1, 1, 1, 1]
]

start_poss = [(1, 1), (1, 3), (3, 1)]
goal_poss = [(3, 3), (3, 1), (1, 3)]
num_agents = 3
width = 5
height = 5
seed = 1234
time_limit = 30.0
local_agents = 2
```

**Output**:
```python
paths = [
    [(1, 1), (2, 1), (3, 1), (3, 2), (3, 3)],  # Agent 0: 5 steps
    [(1, 3), (2, 3), (3, 3), (3, 2), (3, 1)],  # Agent 1: 5 steps
    [(3, 1), (3, 2), (3, 3), (2, 3), (1, 3)],  # Agent 2: 5 steps
]

success = True
num_collisions = 0
makespan = 5
runtime = 0.023
```

### Ví dụ 2: Map lớn, 20 agents

**Input**:
```python
obs_map = [[...]]  # 432x343 map
start_poss = [(234, 156), (98, 267), ..., (345, 89)]  # 20 positions
goal_poss = [(301, 198), (156, 89), ..., (123, 267)]  # 20 positions
num_agents = 20
width = 432
height = 343
seed = 42
time_limit = 30.0
local_agents = 8
```

**Output**:
```python
paths = [
    [(234, 156), (235, 156), ..., (301, 198)],  # Agent 0: 113 steps
    [(98, 267), (98, 266), ..., (156, 89)],     # Agent 1: 236 steps
    # ... 18 paths khác
]

success = True
num_collisions = 0
makespan = 236  # Agent 1 chậm nhất
runtime = 2.145
```

---

## 🎯 METRICS & OPTIMIZATION

### Cost Function (Mục tiêu tối ưu)

LNS2+RL tối ưu hóa:
1. **Primary**: Minimize collisions (`num_collisions = 0`)
2. **Secondary**: Minimize makespan
3. **Tertiary**: Minimize sum-of-costs

```python
sum_of_costs = sum(len(path) for path in paths)
```

### Quality Metrics

```python
# 1. Success rate
success_rate = (số instances success) / (tổng số instances)

# 2. Average makespan
avg_makespan = sum(makespan_i) / n_instances

# 3. Average runtime
avg_runtime = sum(runtime_i) / n_instances

# 4. Collision-free rate
collision_free_rate = (số instances có num_collisions=0) / n_instances
```

---

## 🛠️ VALIDATION & ERROR HANDLING

### Input Validation
```python
def validate_input(obs_map, start_poss, goal_poss, num_agents, width, height):
    # Check dimensions
    assert len(obs_map) == height
    assert all(len(row) == width for row in obs_map)
    
    # Check number of agents
    assert len(start_poss) == num_agents
    assert len(goal_poss) == num_agents
    
    # Check positions are walkable
    for i in range(num_agents):
        sy, sx = start_poss[i]
        gy, gx = goal_poss[i]
        assert obs_map[sy][sx] == 0, f"Start {i} not walkable"
        assert obs_map[gy][gx] == 0, f"Goal {i} not walkable"
        assert (sy, sx) != (gy, gx), f"Agent {i}: start == goal"
    
    # Check no duplicate start positions
    assert len(set(start_poss)) == num_agents, "Duplicate start positions"
    
    return True
```

### Output Validation
```python
def validate_output(paths, start_poss, goal_poss, obs_map):
    # Check paths exist
    assert len(paths) == len(start_poss)
    
    for i, path in enumerate(paths):
        # Check start and goal
        assert path[0] == start_poss[i]
        assert path[-1] == goal_poss[i]
        
        # Check all positions walkable
        for (y, x) in path:
            assert obs_map[y][x] == 0
        
        # Check valid moves
        for t in range(len(path) - 1):
            y1, x1 = path[t]
            y2, x2 = path[t + 1]
            dist = abs(y2 - y1) + abs(x2 - x1)
            assert dist <= 1, f"Invalid move at timestep {t}"
    
    # Check no collisions
    max_len = max(len(path) for path in paths)
    for t in range(max_len):
        positions = set()
        for path in paths:
            if t < len(path):
                pos = path[t]
            else:
                pos = path[-1]  # Agent đứng yên tại goal
            assert pos not in positions, f"Collision at timestep {t}"
            positions.add(pos)
    
    return True
```

---

## 📚 REFERENCES

### Code Example
```python
# File: tools/map_loader_interactive.py
def run_lns2_on_map(grid, agents_data, seed=1234, time_limit=30.0, local_agents=8):
    """
    INPUT:
    - grid: 2D list of chars
    - agents_data: [{"id": i, "start": [x, y], "goal": [x, y]}, ...]
    - seed: int
    - time_limit: float
    - local_agents: int
    
    OUTPUT:
    - paths: List of paths (each path is list of (row, col))
    - success: bool
    - num_collisions: int
    - makespan: int
    - runtime: float
    """
    # ... implementation ...
```

### Related Files
- `tools/map_loader_interactive.py` - LNS2 wrapper
- `tools/visualize_lns2.py` - Visualization
- `tools/generate_tasks.py` - Generate task instances
- `lns2/build/my_lns2.so` - LNS2 C++ module

---

**Version**: 1.0  
**Last Updated**: 2025-12-01  
**Author**: LNS2-RL Project
