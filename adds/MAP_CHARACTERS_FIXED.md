# 🗺️ MAP CHARACTERS - Chi Tiết

## ⚠️ QUAN TRỌNG: WALKABLE vs NON-WALKABLE

### ✅ WALKABLE (Agents có thể đi)
- **`.`** - Empty floor / Ground
  - Màu: Trắng xám nhạt (240, 240, 240)
  - Đây là **DUY NHẤT** ký tự mà agents được phép di chuyển

### ❌ NON-WALKABLE (Agents KHÔNG thể đi)
- **`@`** - Obstacle / Out of bounds
  - Màu: Xám đậm (50, 50, 50)
  - Tường, chướng ngại vật
  
- **`T`** - Tree
  - Màu: Xanh lá (34, 139, 34)
  - Cây cối, không thể đi qua
  
- **`S`** - Swamp
  - Màu: Xanh tím (100, 100, 200)
  - Đầm lầy, không thể đi qua
  
- **`W`** - Water
  - Màu: Xanh nước biển (70, 130, 180)
  - Nước, không thể đi qua

## 🔧 Implementation

### map_loader.py
```python
def get_walkable_cells(grid):
    """CHỈ trả về các ô có ký tự '.'"""
    walkable = []
    for y in range(len(grid)):
        for x in range(len(grid[y])):
            if grid[y][x] == '.':  # CHỈ '.' mới được phép
                walkable.append((x, y))
    return walkable
```

### grid_to_obstacle_map (cho LNS2)
```python
def grid_to_obstacle_map(grid):
    """Chuyển grid sang format cho LNS2"""
    obs_map = []
    for row in grid:
        obs_row = []
        for cell in row:
            # 0 = walkable, 1 = obstacle
            obs_row.append(0 if cell == '.' else 1)
        obs_map.append(obs_row)
    return obs_map
```

## 📊 Ví Dụ Map

```
@@@@@@@@@@@@
@..........@
@..TT......@
@..TT...@@.@
@.....WW...@
@....WWWW..@
@..SS......@
@@@@@@@@@@@@
```

### Phân Tích:
- **`@`**: Tường viền và chướng ngại vật nhỏ
- **`.`**: Vùng walkable (trắng xám) - Agents chỉ được đi đây
- **`T`**: Cây (xanh lá) - KHÔNG đi được
- **`W`**: Nước (xanh nước) - KHÔNG đi được
- **`S`**: Đầm lầy (xanh tím) - KHÔNG đi được

## 🐛 Bug Cũ (ĐÃ FIX)

### Trước khi fix:
```python
# BUG: Cho phép mọi ký tự trừ '@'
if grid[y][x] != '@':
    walkable.append((x, y))
# → Agents có thể đi vào T, S, W ❌
```

### Sau khi fix:
```python
# CORRECT: Chỉ cho phép '.'
if grid[y][x] == '.':
    walkable.append((x, y))
# → Agents CHỈ đi trong vùng '.' ✅
```

## ✅ Kiểm Tra Sau Fix

### Test 1: Đếm walkable cells
```python
grid = read_map_file("Map/den312d_map3.map")
walkable = get_walkable_cells(grid)

# Kiểm tra: Không có ký tự nào khác '.'
for (x, y) in walkable:
    assert grid[y][x] == '.', f"Error: ({x}, {y}) has '{grid[y][x]}'"
print(f"✓ All {len(walkable)} cells are '.'")
```

### Test 2: Obstacle map
```python
obs_map = grid_to_obstacle_map(grid)

# Kiểm tra: Chỉ '.' -> 0, còn lại -> 1
for y, row in enumerate(grid):
    for x, cell in enumerate(row):
        expected = 0 if cell == '.' else 1
        assert obs_map[y][x] == expected
print("✓ Obstacle map correct")
```

### Test 3: Agents không spawn vào non-walkable
```python
agents = generate_agents_from_walkable(walkable, n_agents=20)

for agent in agents:
    sx, sy = agent['start']
    gx, gy = agent['goal']
    
    assert grid[sy][sx] == '.', f"Start at ({sx},{sy}) is '{grid[sy][sx]}'"
    assert grid[gy][gx] == '.', f"Goal at ({gx},{gy}) is '{grid[gy][gx]}'"
    
print("✓ All agents spawn in '.' cells")
```

## 🎨 Visual Reference

```
Trước khi fix:
┌─────────────────────────────┐
│ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ │
│ ▓░░░●🌳🌳░░░░░░░░░░░░░░░▓ │  ← Agent đi vào cây ❌
│ ▓░░░🌳🌳░░●░░░░░░░░░░░░▓ │  
│ ▓░░░░░░░💧💧●░░░░░░░░░░▓ │  ← Agent đi vào nước ❌
│ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ │
└─────────────────────────────┘

Sau khi fix:
┌─────────────────────────────┐
│ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ │
│ ▓●░░🌳🌳░░░░░░░░░░░░░●▓ │  ← Agent CHỈ đi trong ░ ✅
│ ▓░░░🌳🌳●░░░░░░░░░░░░░▓ │  
│ ▓░●░░░░░💧💧░░░░░░░░░░▓ │  ← KHÔNG đi vào 🌳💧 ✅
│ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ │
└─────────────────────────────┘
```

## 📝 Notes

1. **Map files chuẩn**: Chỉ có 5 ký tự: `.`, `@`, `T`, `S`, `W`
2. **Các ký tự khác**: Nếu có, được coi là obstacle (để an toàn)
3. **Performance**: `cell == '.'` nhanh hơn `cell != '@' and cell != 'T' ...`
4. **Backward compatibility**: Nếu cần hỗ trợ thêm terrain types, thêm vào điều kiện

## 🔄 Migration Guide

Nếu code cũ của bạn đã chạy với bug (cho phép T, S, W):

### Option 1: Chấp nhận fix (Khuyến nghị)
```bash
# Chạy lại với fix mới
python3 tools/demo_lns2_full.py --agents 20
# → Agents CHỈ đi trong '.' (đúng chuẩn)
```

### Option 2: Tăng min_dist hoặc giảm agents
```bash
# Nếu không đủ '.' cells, điều chỉnh tham số
python3 tools/demo_lns2_full.py --agents 15 --min_dist 8
```

### Option 3: Chuyển map characters (Nếu muốn terrain passable)
```python
# Chỉnh sửa map file: chuyển T, S, W thành '.'
# (KHÔNG khuyến nghị - vi phạm semantics)
```

## ✅ Kết Luận

**Sau khi fix**:
- ✅ Agents CHỈ spawn và di chuyển trong vùng `'.'`
- ✅ KHÔNG thể đi vào `'T'`, `'S'`, `'W'`, `'@'`
- ✅ Đúng chuẩn map file format
- ✅ LNS2 paths hoàn toàn valid

**Files đã fix**:
1. `tools/map_loader.py` - `get_walkable_cells()`
2. `tools/map_loader_interactive.py` - `grid_to_obstacle_map()`
3. `tools/visualize_lns2.py` - `grid_to_obstacle_map()`
4. `GUIDE_AGENTS.md` - Documentation

---

**Tested**: 2025-12-01  
**Version**: Fixed v1.1
