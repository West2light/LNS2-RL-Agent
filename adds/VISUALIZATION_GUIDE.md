# 🎨 VISUALIZATION GUIDE - LNS2+RL

## 🖼️ Màn Hình Hiển Thị

Khi chạy demo, bạn sẽ thấy cửa sổ pygame với:

```
┌─────────────────────────────────────────────────────┐
│  Timestep: 45/423                                   │
│  Agents: 20                                         │
│  Press ESC to exit                                  │
│                                                     │
│  ╔═══════════════════════════════════════╗         │
│  ║ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ ║         │
│  ║ ▓░░░░░░░░░░●₀░░░░░⊙₀░░░░░░░░░░░░░▓ ║         │
│  ║ ▓░░●₁░░░░░░░░░░░░░░░░░░░░░●₂░░░░▓ ║         │
│  ║ ▓░░░░░░░░░░░░░░▓▓▓▓▓░░░░░░░░░░░░▓ ║         │
│  ║ ▓░⊙₁░░░░░░░░░░░░░░░░░░░●₃░░░⊙₂░▓ ║         │
│  ║ ▓░░░░░●₄░░░░░░░░░░░░░░░░░░░░░░░▓ ║         │
│  ║ ▓░░░░░░░░░⊙₃░░░░░░░⊙₄░░░░░░░░░░▓ ║         │
│  ║ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ ║         │
│  ╚═══════════════════════════════════════╝         │
└─────────────────────────────────────────────────────┘

Chú thích:
  ▓   = Obstacle (tường, không thể đi qua)
  ░   = Walkable (có thể đi)
  ●   = Agent (vòng tròn màu với số ID)
  ⊙   = Goal (vòng tròn viền - đích đến của agent)
```

## 🎨 Màu Sắc

### Obstacle (Tường)
- **Màu**: Xám đậm (50, 50, 50)
- **Ký tự trong map**: `@`
- **Ý nghĩa**: Không thể đi qua

### Walkable (Ô Trống)
- **Màu**: Trắng xám nhạt (240, 240, 240)
- **Ký tự trong map**: `.`
- **Ý nghĩa**: Agents có thể di chuyển

### Agents
- **Màu**: Tự động (gradient màu rainbow) hoặc custom
- **Hiển thị**: Vòng tròn đầy với số ID ở giữa
- **Ví dụ**:
  - Agent 0: Đỏ
  - Agent 1: Cam
  - Agent 2: Vàng
  - Agent 3: Xanh lá
  - ...

### Goals
- **Màu**: Cùng màu agent nhưng sáng hơn
- **Hiển thị**: Vòng tròn viền (không đầy)
- **Ý nghĩa**: Đích đến của agent tương ứng

## 📊 Thông Tin Hiển Thị

### Góc Trên Trái
```
Timestep: 45/423
Agents: 20
Press ESC to exit
```

- **Timestep**: Bước thời gian hiện tại / tổng số bước
- **Agents**: Tổng số agents
- **Hướng dẫn**: Nhấn ESC để thoát

## 🎬 Animation

### Hoạt Động
1. **Khởi tạo**: Agents xuất hiện tại vị trí start (màu sắc)
2. **Di chuyển**: Agents di chuyển từng ô theo paths từ LNS2
3. **Đến đích**: Agents đến goal và dừng lại
4. **Lặp lại**: Animation có thể lặp lại hoặc dừng

### Tốc Độ
- **animation_speed = 3**: Nhanh (3 frames/timestep)
- **animation_speed = 10**: Vừa (10 frames/timestep) - mặc định
- **animation_speed = 20**: Chậm (20 frames/timestep)

Công thức: `thời_gian_thực = (makespan × animation_speed) / 30 giây`

Ví dụ: makespan=423, speed=10 → ~141 giây = 2.35 phút

## 🎮 Tương Tác

### Phím Tắt
- **ESC**: Thoát visualization
- **Đóng cửa sổ**: Thoát visualization

### Hiện Tại Không Hỗ Trợ
- Pause/Resume (có thể thêm sau)
- Tua nhanh/chậm realtime
- Zoom in/out

## 📐 Kích Thước

### Cell Size Tự Động
```python
cell_size = min(
    max_window_width / map_width,
    max_window_height / map_height
)
```

- Map nhỏ (50x50): cell_size có thể là 15-20px
- Map vừa (200x200): cell_size có thể là 5-8px
- Map lớn (500x500): cell_size có thể là 2-3px

### Cell Size Manual
```bash
# Ví dụ: đặt cell_size = 10px
python3 tools/demo_lns2_full.py --cell_size 10
```

## 🎯 Ví Dụ Visualization

### Ví dụ 1: Map Nhỏ (50x50, 10 agents)
```
Cell size: 16px
Window: 800x800
Animation: Rõ ràng, dễ theo dõi từng agent
```

### Ví dụ 2: Map Trung (200x200, 30 agents)
```
Cell size: 5px
Window: 1000x1000
Animation: Vừa phải, có thể thấy tổng quan
```

### Ví dụ 3: Map Lớn (432x343, 50 agents)
```
Cell size: 2px
Window: 864x686
Animation: Nhỏ, phù hợp xem tổng quan hệ thống
```

## 🔍 Debugging Visual

### Agent Không Di Chuyển
- **Nguyên nhân**: Path rỗng hoặc chỉ có 1 timestep
- **Kiểm tra**: Xem console output "makespan"

### Agent Biến Mất
- **Nguyên nhân**: Vị trí nằm ngoài screen
- **Giải pháp**: Giảm cell_size hoặc kiểm tra map

### Màu Giống Nhau
- **Nguyên nhân**: Quá nhiều agents
- **Giải pháp**: Dùng `--color auto` cho gradient tốt hơn

### Animation Quá Nhanh/Chậm
- **Giải pháp**: Điều chỉnh `--animation_speed`
  ```bash
  # Nhanh hơn
  python3 tools/demo_lns2_full.py --animation_speed 5
  
  # Chậm hơn
  python3 tools/demo_lns2_full.py --animation_speed 15
  ```

## 🎨 Tùy Chỉnh Màu Sắc

### Auto (Mặc định)
```bash
python3 tools/demo_lns2_full.py --color auto
```
→ Gradient rainbow từ đỏ → xanh lá → xanh dương → tím

### Đơn Sắc
```bash
# Tất cả agents màu đỏ (các shade khác nhau)
python3 tools/demo_lns2_full.py --color red

# Các lựa chọn: red, blue, green, yellow, cyan, magenta
python3 tools/demo_lns2_full.py --color blue
```

## 📊 Console Output

Trong khi visualization chạy, console hiển thị:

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

[Pygame window mở ra với animation]
```

## 💡 Tips

### 1. Xem Chi Tiết Agents
```bash
# Cell size lớn hơn để xem rõ
python3 tools/demo_lns2_full.py --agents 5 --cell_size 20
```

### 2. Test Nhanh
```bash
# Animation nhanh, ít agents
python3 tools/demo_lns2_full.py --agents 5 --animation_speed 3
```

### 3. Demo Ấn Tượng
```bash
# Nhiều agents, màu auto, tốc độ vừa
python3 tools/demo_lns2_full.py --agents 50 --color auto --animation_speed 8
```

### 4. Screenshot
- Dùng tools screenshot của OS
- Hoặc thêm code lưu frame (có thể customize)

## 🎓 Hiểu Visualization

### Không Collision
- Không có 2 agents nào ở cùng 1 ô tại cùng thời điểm
- LNS2 đảm bảo điều này

### Di Chuyển Hợp Lệ
- Agents chỉ đi trong walkable cells (không vào `@`)
- Mỗi timestep di chuyển 1 ô (hoặc đứng yên)

### Makespan
- Thời gian agent chậm nhất đến goal
- Trong visualization là timestep cuối cùng

---

**Thử ngay**: `python3 tools/demo_lns2_full.py --agents 20`
