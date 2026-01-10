# 📖 LNS2+RL AGENTS - QUICK INDEX

## 🚀 BẮT ĐẦU NHANH

### Lệnh đầu tiên bạn cần chạy:
```bash
python3 tools/demo_lns2_full.py --map den312d_map3.map --agents 20
```

**Hoặc dùng script tự động**:
```bash
./quick_start.sh
```

---

## 📚 TÀI LIỆU

| File | Nội Dung | Khi Nào Đọc |
|------|----------|-------------|
| **SUMMARY.md** | Tóm tắt toàn bộ hệ thống | Đọc đầu tiên để hiểu tổng quan |
| **GUIDE_AGENTS.md** | Hướng dẫn chi tiết, ví dụ code | Khi muốn tích hợp vào code riêng |
| **tools/README_DEMO.md** | Chi tiết về demo_lns2_full.py | Khi cần tùy chỉnh tham số |
| **INDEX.md** | File này | Tra cứu nhanh |

---

## 🛠️ TOOLS CHÍNH

### 1. Demo Hoàn Chỉnh (KHUYẾN NGHỊ)
```bash
python3 tools/demo_lns2_full.py [options]
```
**Chức năng**: Đọc map → Sinh agents → Chạy LNS2 → Visualization  
**Tài liệu**: `tools/README_DEMO.md`

### 2. Test Môi Trường
```bash
python3 tools/test_environment.py
```
**Chức năng**: Kiểm tra dependencies và LNS2 module

### 3. Sinh Agents Interactive
```bash
python3 tools/map_loader_interactive.py --map <file> --agents <n>
```
**Chức năng**: Sinh agents và hiển thị với LNS2

### 4. Tạo Task JSON
```bash
python3 tools/generate_tasks.py --map <file> --agents <n> --instances <m>
```
**Chức năng**: Tạo nhiều task instances để lưu trữ

### 5. Visualize Task JSON
```bash
python3 tools/visualize_lns2.py --task <file.json>
```
**Chức năng**: Hiển thị visualization từ task đã lưu

---

## 💻 CODE PYTHON

### Import Modules
```python
from tools.map_loader import read_map_file, get_walkable_cells
from tools.map_loader_interactive import (
    generate_agents_from_walkable,
    run_lns2_on_map,
    draw_map_with_agents
)
```

### Pipeline Cơ Bản
```python
# 1. Đọc map
grid = read_map_file("Map/den312d_map3.map")

# 2. Lấy walkable cells
walkable = get_walkable_cells(grid)

# 3. Sinh agents (chỉ trong walkable)
agents = generate_agents_from_walkable(walkable, n_agents=20, min_dist=10)

# 4. Chạy LNS2
paths, success, _, makespan, runtime = run_lns2_on_map(grid, agents)

# 5. Visualization
draw_map_with_agents(grid, agents, paths)
```

---

## 🎯 USE CASES PHỔ BIẾN

### Demo Nhanh (10 agents)
```bash
python3 tools/demo_lns2_full.py --map den312d_map3.map --agents 10 --animation_speed 5
```

### Test Với Nhiều Agents (50 agents)
```bash
python3 tools/demo_lns2_full.py --map den520d_map4.map --agents 50 --time_limit 60
```

### Chỉ Xem Agents (Không LNS2)
```bash
python3 tools/demo_lns2_full.py --agents 30 --no_lns2
```

### Tạo Dataset
```bash
python3 tools/generate_tasks.py --map Map/den312d_map3.map --agents 25 --instances 100
```

### Visualize Kết Quả Đã Lưu
```bash
python3 tools/visualize_lns2.py --task output/result_task_0.json --output
```

---

## ⚙️ THAM SỐ QUAN TRỌNG

| Tham số | Mặc định | Mô tả | Gợi ý |
|---------|----------|-------|-------|
| `--map` | den312d_map3.map | File map | Dùng file trong `Map/` |
| `--agents` | 20 | Số agents | ≤ walkable_cells/2 |
| `--min_dist` | 10 | Khoảng cách min | 10-20 (map nhỏ), 20-50 (map lớn) |
| `--time_limit` | 30.0 | Thời gian LNS2 (s) | 30s (≤30 agents), 60s (>30) |
| `--local_agents` | 8 | Số agents replan | 8-15 |
| `--animation_speed` | 10 | Tốc độ animation | 3-5 (nhanh), 15-20 (chậm) |
| `--color` | auto | Màu agents | auto/red/blue/green/... |

---

## 🔍 TROUBLESHOOTING NHANH

| Lỗi | Giải pháp |
|-----|-----------|
| "Không đủ ô walkable" | Giảm `--agents` hoặc `--min_dist` |
| "LNS2 module không có" | Build LNS2 hoặc dùng `--no_lns2` |
| "pygame not found" | `pip install pygame` |
| LNS2 chạy lâu | Tăng `--time_limit` hoặc giảm `--agents` |
| Animation chậm | Giảm `--animation_speed` |

---

## 📁 CẤU TRÚC WORKSPACE

```
LNS2-RL/
├── INDEX.md                    ← File này
├── SUMMARY.md                  ← Tóm tắt tổng thể
├── GUIDE_AGENTS.md            ← Hướng dẫn chi tiết
├── quick_start.sh             ← Script chạy nhanh
│
├── tools/
│   ├── demo_lns2_full.py       ⭐ Demo hoàn chỉnh
│   ├── test_environment.py     Check dependencies
│   ├── README_DEMO.md          Chi tiết demo
│   │
│   ├── map_loader.py           Đọc map
│   ├── map_loader_interactive.py  Sinh agents + LNS2
│   ├── generate_tasks.py       Tạo tasks
│   └── visualize_lns2.py       Visualize
│
└── Map/                        Các file .map
```

---

## ✅ WORKFLOW

```
1. Test → python3 tools/test_environment.py
2. Demo → python3 tools/demo_lns2_full.py --agents 10
3. Tùy chỉnh → Xem GUIDE_AGENTS.md
4. Tích hợp → Dùng code Python trong GUIDE_AGENTS.md
```

---

## 🎓 HỌC THÊM

- **Cơ bản**: Đọc `SUMMARY.md`
- **Chi tiết**: Đọc `GUIDE_AGENTS.md`
- **Demo script**: Đọc `tools/README_DEMO.md`
- **Source code**: Xem `tools/map_loader_interactive.py`

---

## 💡 GHI NHỚ

✅ Agents CHỈ spawn trong walkable cells  
✅ LNS2 đảm bảo paths không collision  
✅ Visualization validate positions trước khi vẽ  

**Không thể xảy ra**: Agents đi vào tường hoặc obstacle!

---

**Bắt đầu ngay**: `python3 tools/demo_lns2_full.py --agents 20`
