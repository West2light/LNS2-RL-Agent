# 🚀 Demo LNS2+RL - Hướng Dẫn Sử Dụng

## 📋 Tổng Quan

Hệ thống demo này giúp bạn:
1. **Đọc map** từ file `.map`
2. **Sinh agents tự động** trong vùng walkable
3. **Chạy thuật toán LNS2+RL** để tìm đường đi
4. **Hiển thị visualization** với animation

## 🎯 Sử Dụng Nhanh

### Ví dụ 1: Demo cơ bản (20 agents)
```bash
python tools/demo_lns2_full.py --map den312d_map3.map --agents 20
```

### Ví dụ 2: Nhiều agents hơn (50 agents)
```bash
python tools/demo_lns2_full.py --map den312d_map3.map --agents 50 --min_dist 15
```

### Ví dụ 3: Chỉ xem agents mà không chạy LNS2
```bash
python tools/demo_lns2_full.py --map den312d_map3.map --agents 30 --no_lns2
```

### Ví dụ 4: Tùy chỉnh đầy đủ
```bash
python tools/demo_lns2_full.py \
  --map den312d_map3.map \
  --agents 40 \
  --min_dist 20 \
  --seed 123 \
  --time_limit 60.0 \
  --local_agents 10 \
  --color blue \
  --animation_speed 5
```

## ⚙️ Tham Số Chi Tiết

### 🗺️ Tham số Map
- `--map <file>`: Tên file map trong thư mục `Map/` hoặc đường dẫn đầy đủ
  - Mặc định: `den312d_map3.map`

### 🤖 Tham số Agents
- `--agents <số>`: Số lượng agents
  - Mặc định: 20
  - Lưu ý: Cần đủ ô walkable (ít nhất 2 × số agents)

- `--min_dist <số>`: Khoảng cách Manhattan tối thiểu giữa start và goal
  - Mặc định: 10
  - Càng lớn càng khó sinh agents

- `--seed <số>`: Random seed để sinh agents
  - Mặc định: 42
  - Dùng cùng seed để tái tạo lại agents giống hệt

### 🧠 Tham số LNS2
- `--lns2_seed <số>`: Random seed cho thuật toán LNS2
  - Mặc định: 1234

- `--time_limit <giây>`: Thời gian tối đa chạy LNS2
  - Mặc định: 30.0
  - Tăng lên nếu có nhiều agents

- `--local_agents <số>`: Số agents local để replan trong LNS2
  - Mặc định: 8
  - Tham số quan trọng của LNS2

- `--no_lns2`: Chỉ hiển thị agents mà không chạy LNS2

### 🎨 Tham số Visualization
- `--color <màu>`: Màu sắc cho agents
  - Choices: `auto`, `red`, `blue`, `green`, `yellow`, `cyan`, `magenta`
  - Mặc định: `auto` (tự động tạo màu gradient)

- `--cell_size <px>`: Kích thước mỗi ô (pixels)
  - Mặc định: None (tự động tính toán để vừa màn hình)

- `--animation_speed <số>`: Tốc độ animation
  - Mặc định: 10 frames per timestep
  - Số càng lớn animation càng chậm

## 📊 Quy Trình Hoạt Động

```
┌─────────────────┐
│  1. Đọc Map     │  ← Từ file .map
└────────┬────────┘
         ↓
┌─────────────────┐
│  2. Get Walkable│  ← Lấy danh sách ô có thể đi
└────────┬────────┘
         ↓
┌─────────────────┐
│  3. Sinh Agents │  ← Random start/goal trong walkable
└────────┬────────┘
         ↓
┌─────────────────┐
│  4. Chạy LNS2   │  ← Tìm paths không collision
└────────┬────────┘
         ↓
┌─────────────────┐
│  5. Visualization│ ← Animation agents di chuyển
└─────────────────┘
```

## 🔍 Output Mẫu

```
======================================================================
BƯỚC 1: ĐANG ĐỌC MAP...
======================================================================
✓ Đã đọc map: den312d_map3.map
  - Kích thước: 432 x 343
  - Tổng số ô: 148,176

======================================================================
BƯỚC 2: ĐANG LẤY CÁC Ô WALKABLE...
======================================================================
✓ Tìm thấy 87,234 ô walkable (58.9%)

======================================================================
BƯỚC 3: ĐANG SINH 20 AGENTS...
======================================================================
✓ Đã sinh 20 agents thành công!
  - Random seed: 42
  - Khoảng cách tối thiểu start-goal: 10

  Một số agents mẫu:
    Agent 0: Start(234,156) → Goal(301,198), dist=113
    Agent 1: Start(98,267) → Goal(156,89), dist=236
    Agent 2: Start(345,123) → Goal(278,267), dist=211
    ... và 17 agents khác

======================================================================
BƯỚC 4: TẠO MÀU SẮC CHO AGENTS...
======================================================================
✓ Đã tạo màu sắc: auto

======================================================================
BƯỚC 5: CHẠY THUẬT TOÁN LNS2+RL VÀ HIỂN THỊ
======================================================================
  - LNS2 seed: 1234
  - Time limit: 30.0s
  - Local agents: 8

  - Cell size: auto
  - Animation speed: 10 frames/timestep

  Nhấn ESC để thoát visualization...

Cell size tự động: 2px

============================================================
ĐANG CHẠY THUẬT TOÁN LNS2...
============================================================
Kết quả: success=True, collisions=0, makespan=423, runtime=2.145s

[Cửa sổ pygame hiển thị animation]

======================================================================
✓ HOÀN THÀNH!
======================================================================
```

## 💡 Tips & Tricks

### 1. Map quá lớn, hiển thị chậm?
```bash
# Giảm số agents hoặc tăng cell_size
python tools/demo_lns2_full.py --map big_map.map --agents 10 --cell_size 5
```

### 2. LNS2 chạy quá lâu?
```bash
# Giảm time_limit hoặc số agents
python tools/demo_lns2_full.py --agents 15 --time_limit 10.0
```

### 3. Muốn animation chạy nhanh hơn?
```bash
# Giảm animation_speed
python tools/demo_lns2_full.py --animation_speed 3
```

### 4. Kiểm tra xem có đủ ô walkable không?
```bash
# Chạy map_loader.py để xem thông tin
python tools/map_loader.py
```

## 🛠️ Các Tools Liên Quan

1. **`map_loader.py`**: Đọc và hiển thị map
   ```bash
   python tools/map_loader.py
   ```

2. **`map_loader_interactive.py`**: Sinh agents và chạy LNS2
   ```bash
   python tools/map_loader_interactive.py --map den312d_map3.map --agents 30
   ```

3. **`generate_tasks.py`**: Tạo task instances JSON
   ```bash
   python tools/generate_tasks.py --map Map/den312d_map3.map --agents 20 --instances 10
   ```

4. **`visualize_lns2.py`**: Visualize từ task JSON
   ```bash
   python tools/visualize_lns2.py --task tasks/instance_0.json
   ```

## ❓ FAQ

**Q: Lỗi "Không đủ ô walkable"?**
A: Giảm số agents hoặc giảm min_dist.

**Q: LNS2 không giải quyết hết collisions?**
A: Tăng time_limit hoặc điều chỉnh local_agents.

**Q: Agents di chuyển vào tường?**
A: Không thể xảy ra vì agents chỉ được sinh trong vùng walkable và LNS2 đảm bảo paths hợp lệ.

**Q: Muốn lưu lại kết quả?**
A: Dùng `generate_tasks.py` để tạo task JSON, sau đó dùng `multi_eval.py` để chạy và lưu kết quả.

## 📝 Lưu Ý

- Agents chỉ được spawn/di chuyển trong các ô có `grid[y][x] != '@'`
- Thuật toán LNS2 đảm bảo không có collision giữa các agents
- Animation hiển thị realtime, nhấn ESC để thoát bất kỳ lúc nào

## 🎓 Ví Dụ Nâng Cao

### Benchmark với nhiều configurations
```bash
# Test với số agents khác nhau
for n in 10 20 30 40 50; do
  echo "Testing with $n agents..."
  python tools/demo_lns2_full.py --map den312d_map3.map --agents $n --time_limit 60
done
```

### So sánh với seeds khác nhau
```bash
# Test với seeds khác nhau để xem tính ổn định
for seed in 1 2 3 4 5; do
  python tools/demo_lns2_full.py --agents 30 --seed $seed --lns2_seed $seed
done
```

---

**Tác giả**: LNS2-RL Project  
**Phiên bản**: 1.0  
**Cập nhật**: 2025-12-01
