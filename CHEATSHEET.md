# ⚡ CHEATSHEET - LNS2+RL Quick Reference

## 🚀 Lệnh Cơ Bản

```bash
# Demo đơn giản nhất
python3 tools/demo_lns2_full.py

# Tùy chỉnh agents
python3 tools/demo_lns2_full.py --agents 30

# Map khác
python3 tools/demo_lns2_full.py --map den520d_map4.map

# 🎬 GHI VIDEO (MỚI)
python3 tools/demo_lns2_full.py --agents 20 --record

# Full options
python3 tools/demo_lns2_full.py --map <file> --agents <n> --min_dist <d> \
  --time_limit <t> --animation_speed <s> --color <c>
  
# Full options với video
python3 tools/demo_lns2_full.py --map <file> --agents <n> \
  --record --output <video.mp4> --video_fps <fps>
```

## 📋 Tham Số

| Tham số | Giá trị | Mô tả |
|---------|---------|-------|
| `--map` | file.map | File map trong Map/ |
| `--agents` | số | Số agents (≤ walkable/2) |
| `--min_dist` | số | Khoảng cách min start-goal |
| `--seed` | số | Random seed sinh agents |
| `--lns2_seed` | số | Random seed LNS2 |
| `--time_limit` | giây | Thời gian max LNS2 |
| `--local_agents` | số | Số agents replan |
| `--color` | auto/red/... | Màu agents |
| `--cell_size` | px | Kích thước ô |
| `--animation_speed` | số | Frames/timestep |
| `--no_lns2` | flag | Không chạy LNS2 |
| **VIDEO** | | |
| `--record` | flag | Ghi video thay vì hiển thị |
| `--output` | file | Tên file video (.mp4, .gif) |
| `--video_fps` | số | FPS của video (5-30) |
| `--video_backend` | backend | opencv/imageio/pillow/auto |

## 🎯 Use Cases Phổ Biến

```bash
# 1. Test nhanh
python3 tools/demo_lns2_full.py --agents 10 --animation_speed 5

# 2. Demo ấn tượng
python3 tools/demo_lns2_full.py --agents 50 --color auto

# 3. Debugging
python3 tools/demo_lns2_full.py --agents 5 --cell_size 20 --animation_speed 15

# 4. Benchmark
python3 tools/demo_lns2_full.py --agents 100 --time_limit 120

# 5. Chỉ xem agents
python3 tools/demo_lns2_full.py --agents 20 --no_lns2
```

## 💻 Code Python

### Import
```python
from tools.map_loader import read_map_file, get_walkable_cells
from tools.map_loader_interactive import (
    generate_agents_from_walkable, run_lns2_on_map, draw_map_with_agents
)
```

### Pipeline
```python
grid = read_map_file("Map/den312d_map3.map")
walkable = get_walkable_cells(grid)
agents = generate_agents_from_walkable(walkable, n_agents=20)
paths, success, _, makespan, runtime = run_lns2_on_map(grid, agents)
draw_map_with_agents(grid, agents, paths)
```

## 🔧 Tools

| Tool | Lệnh |
|------|------|
| Demo hoàn chỉnh | `python3 tools/demo_lns2_full.py` |
| Test env | `python3 tools/test_environment.py` |
| Sinh agents | `python3 tools/map_loader_interactive.py` |
| Tạo tasks | `python3 tools/generate_tasks.py` |
| Visualize | `python3 tools/visualize_lns2.py` |
| Quick start | `./quick_start.sh` |

## 📚 Tài Liệu

| File | Nội dung |
|------|----------|
| INDEX.md | Tra cứu nhanh |
| SUMMARY.md | Tóm tắt tổng thể |
| GUIDE_AGENTS.md | Hướng dẫn chi tiết |
| tools/README_DEMO.md | Chi tiết demo |
| VISUALIZATION_GUIDE.md | Hướng dẫn visualization |
| CHEATSHEET.md | File này |

## 🐛 Troubleshooting

| Lỗi | Fix |
|-----|-----|
| Không đủ walkable | `--agents` nhỏ hơn hoặc `--min_dist` nhỏ hơn |
| LNS2 không có | Build LNS2 hoặc `--no_lns2` |
| pygame not found | `pip install pygame` |
| LNS2 lâu | `--time_limit` lớn hơn hoặc `--agents` nhỏ hơn |
| Animation chậm | `--animation_speed` nhỏ hơn |
| Cửa sổ quá nhỏ | `--cell_size <số_lớn>` |

## ⚙️ Giá Trị Khuyến Nghị

### Số Agents
- **Test**: 5-10
- **Demo**: 20-30
- **Benchmark**: 50-100

### min_dist
- **Map nhỏ (<100x100)**: 10-20
- **Map vừa (100-300)**: 20-40
- **Map lớn (>300)**: 40-100

### time_limit
- **≤20 agents**: 30s
- **20-50 agents**: 60s
- **>50 agents**: 120s+

### animation_speed
- **Nhanh**: 3-5
- **Vừa**: 8-12
- **Chậm**: 15-20

### local_agents (LNS2)
- **Nhỏ**: 5-8 (nhanh, kém tối ưu)
- **Vừa**: 8-12 (cân bằng)
- **Lớn**: 12-20 (chậm, tối ưu hơn)

## 📊 Output

### Console
```
✓ Đã đọc map: <file>
✓ Tìm thấy <n> ô walkable
✓ Đã sinh <m> agents thành công!
✓ Đã tạo màu sắc: <color>
Kết quả: success=<bool>, makespan=<n>, runtime=<t>s
```

### Pygame Window
```
Timestep: <current>/<max>
Agents: <n>
Press ESC to exit
[Map với agents di chuyển]
```

## 🎨 Màu Sắc Map

| Ký tự | Màu | Ý nghĩa |
|-------|-----|---------|
| `@` | Xám đậm | Obstacle |
| `.` | Trắng xám | Walkable |
| `T` | Xanh lá | Tree |
| `S` | Xanh tím | Swamp |
| `W` | Xanh nước | Water |

## 🔑 Đảm Bảo

✅ Agents chỉ spawn trong walkable  
✅ Paths chỉ đi trong walkable  
✅ Không collision giữa agents  
✅ Validation trước khi vẽ  

## 📝 Workflow

```
1. Test env     → python3 tools/test_environment.py
2. Run demo     → python3 tools/demo_lns2_full.py --agents 10
3. Tùy chỉnh    → Xem GUIDE_AGENTS.md
4. Tích hợp     → Import modules trong code
```

## 🎓 Ví Dụ

### Map Files Có Sẵn
```
den312d_map3.map        432x343
den520d_map4.map        512x512
ht_chantry_map5.map     148x148
lak303d_map2.map        194x194
w_woundedcoast_map1.map 1024x1024
```

### Batch Test
```bash
for n in 10 20 30 40 50; do
  echo "Testing $n agents..."
  python3 tools/demo_lns2_full.py --agents $n --time_limit 60
done
```

### Các Seeds Khác Nhau
```bash
for seed in 1 2 3 4 5; do
  python3 tools/demo_lns2_full.py --seed $seed --lns2_seed $seed
done
```

## 💡 Pro Tips

1. **Tốc độ tối ưu**: `--animation_speed 8`
2. **Debug agents**: `--agents 5 --cell_size 20`
3. **Demo đẹp**: `--agents 50 --color auto`
4. **Test nhanh**: `--agents 10 --animation_speed 3`
5. **Map lớn**: Để `--cell_size` auto

## 🆘 Help

```bash
# Xem tất cả options
python3 tools/demo_lns2_full.py --help

# Đọc tài liệu
cat INDEX.md           # Quick reference
cat SUMMARY.md         # Tổng quan
cat GUIDE_AGENTS.md    # Chi tiết
```

---

**Start now**: `python3 tools/demo_lns2_full.py --agents 20`
