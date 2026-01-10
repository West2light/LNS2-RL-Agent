# 📊 Báo Cáo Chi Tiết: Dự Án LNS2-RL

## 1. Giới Thiệu LNS2-RL

### 1.1 LNS2 là gì?

**LNS2 (Large Neighborhood Search 2)** là một thuật toán giải quyết bài toán **Multi-Agent Path Finding (MAPF)** - tìm đường đi cho nhiều agent di chuyển đồng thời trên bản đồ mà không xảy ra va chạm (collision).

**RL (Reinforcement Learning)** được tích hợp để học và cải thiện quá trình chọn lựa agents cần replan trong mỗi iteration của LNS2.

### 1.2 Bài Toán MAPF

```
Input:
  - Bản đồ 2D với các ô walkable (đi được) và obstacle (chướng ngại vật)
  - Danh sách N agents, mỗi agent có vị trí start và goal

Output:
  - N đường đi (paths) từ start → goal
  - Không có 2 agents ở cùng vị trí tại cùng thời điểm
  - Không có 2 agents hoán đổi vị trí (edge collision)
```

### 1.3 Cách Hoạt Động của LNS2

```mermaid
flowchart TD
    A[Khởi tạo paths ban đầu] --> B{Còn collision?}
    B -->|Có| C[Chọn tập agents cần replan]
    C --> D[Xóa paths của agents đã chọn]
    D --> E[Replan paths mới]
    E --> B
    B -->|Không| F[Trả về solution]
```

**Các bước chính:**

1. **Initialization**: Chạy Priority Planning để tìm paths ban đầu
2. **Detection**: Phát hiện collision giữa các agents
3. **Selection**: Chọn tập con agents ("neighborhood") để replan
4. **Replanning**: Tìm paths mới cho tập agents đã chọn
5. **Iteration**: Lặp lại cho đến khi không còn collision hoặc hết thời gian

---

## 2. Kiến Trúc Mã Nguồn

### 2.1 Tổng Quan Cấu Trúc Thư Mục

```
LNS2-RL/
├── Map/                    # 5 bản đồ có sẵn (*.map files)
├── adds/                   # Tài liệu hướng dẫn và tham khảo
├── lns2/                   # Module LNS2 C++ (đã build)
│   └── build/
│       └── my_lns2.so      # Shared library
├── mapf_env/               # Environment cho RL
├── tools/                  # Các công cụ chính
│   ├── enhanced_map_viewer.py  # Viewer cơ bản
│   ├── lns2_viewer.py          # Viewer tích hợp LNS2
│   ├── map_loader.py           # Module đọc map
│   ├── video_record.py         # Quay video
│   └── ...
├── result_record/          # Video đã ghi (*.mp4)
├── mapf_gym.py             # Gym environment
├── model.py                # Neural network model
├── net.py                  # Network architecture
└── multi_eval.py           # Batch evaluation
```

### 2.2 Luồng Xử Lý Chính

```mermaid
flowchart LR
    subgraph Input
        A[Map File .map]
    end
    
    subgraph Processing
        B[map_loader.py] --> C[grid 2D array]
        C --> D[walkable_cells]
        D --> E[generate_agents]
        E --> F[LNS2 Algorithm]
        F --> G[paths]
    end
    
    subgraph Output
        G --> H[pygame Visualization]
        H --> I[Video Recording]
    end
    
    A --> B
```

---

### 2.3 Module Đọc Map: `map_loader.py`

**File**: [map_loader.py](../tools/map_loader.py)

**Chức năng**: Đọc file `.map` và chuyển đổi thành grid 2D

```python
# API chính
from tools.map_loader import read_map_file, get_walkable_cells

# Đọc map file → 2D grid
grid = read_map_file("Map/den312d_map3.map")

# Lấy danh sách ô đi được
walkable = get_walkable_cells(grid)  # [(x, y), ...]
```

**Format file .map**:
```
type octile
height 81
width 65
map
@@@@@@@@@@...
@@....@@@@...
...
```

**Ý nghĩa ký tự**:
| Ký tự | Ý nghĩa | Màu hiển thị |
|-------|---------|--------------|
| `.` | Walkable (đi được) | Xanh lá (60, 180, 120) |
| `@` | Obstacle (chướng ngại) | Tối (45, 45, 60) |
| `T` | Tree (cây) | Nâu (80, 60, 40) |
| `S` | Swamp (đầm lầy) | Xanh đậm (60, 100, 80) |
| `W` | Water (nước) | Xanh dương (50, 80, 140) |

---

### 2.4 Module Điều Khiển Agent

**File**: [lns2_viewer.py](../tools/lns2_viewer.py) - Lines 75-188

#### 2.4.1 Sinh Agents Ngẫu Nhiên

```python
def generate_random_agents(walkable_cells, num_agents, min_distance=10):
    """
    Sinh agents với vị trí start và goal trong vùng walkable
    
    Args:
        walkable_cells: Danh sách ô đi được [(x, y), ...]
        num_agents: Số lượng agents
        min_distance: Khoảng cách tối thiểu giữa start và goal
    
    Returns:
        List agents: [{'id': i, 'start': [x, y], 'goal': [x, y]}, ...]
    """
```

**Đảm bảo**:
- Start và goal đều nằm trong walkable cells
- Không có 2 agents cùng start position
- Khoảng cách Manhattan giữa start-goal ≥ min_distance

#### 2.4.2 Chuyển Đổi Grid → Obstacle Map

```python
def grid_to_obstacle_map(grid):
    """
    Chuyển đổi grid sang format LNS2
    
    '.' → 0 (walkable)
    Khác → 1 (obstacle)
    """
    return [[0 if cell == '.' else 1 for cell in row] for row in grid]
```

#### 2.4.3 Chạy Thuật Toán LNS2

```python
def run_lns2(grid, agents_data, seed=1234, time_limit=30.0, local_agents=8):
    """
    Chạy LNS2 để tìm paths
    
    Args:
        grid: 2D grid từ map file
        agents_data: Danh sách agents
        seed: Random seed
        time_limit: Giới hạn thời gian (giây)
        local_agents: Số agents replan mỗi iteration
    
    Returns:
        paths: List paths cho mỗi agent
        success: True nếu tìm được solution
        num_collisions: Số collision còn lại
        makespan: Thời gian agent chậm nhất đến đích
        runtime: Thời gian thực thi
    """
```

---

### 2.5 Module Hiển Thị Game: Pygame Visualization

**Files chính**:
- [enhanced_map_viewer.py](../tools/enhanced_map_viewer.py) - Viewer cơ bản
- [lns2_viewer.py](../tools/lns2_viewer.py) - Viewer tích hợp đầy đủ

#### 2.5.1 Cấu Trúc Class

```mermaid
classDiagram
    class Config {
        +WINDOW_WIDTH: 1600
        +WINDOW_HEIGHT: 900
        +INFO_PANEL_WIDTH: 380
        +CELL_COLORS: dict
    }
    
    class MapRenderer {
        +grid: 2D array
        +zoom: float
        +offset_x, offset_y: int
        +agents: list
        +paths: list
        +draw(screen)
        +update_positions(timestep)
    }
    
    class InfoPanel {
        +buttons: list
        +input_boxes: list
        +draw(surface)
        +handle_event(event)
    }
    
    class LNS2Viewer {
        +map_renderer: MapRenderer
        +info_panel: InfoPanel
        +animating: bool
        +timestep: int
        +run()
    }
    
    LNS2Viewer --> MapRenderer
    LNS2Viewer --> InfoPanel
    MapRenderer --> Config
    InfoPanel --> Config
```

#### 2.5.2 Tính Năng Giao Diện

| Thành phần | Mô tả |
|------------|-------|
| **Map Area** | Khu vực hiển thị bản đồ với zoom/pan |
| **Info Panel** | Panel bên phải với thông tin và controls |
| **Agent Controls** | Input số agents, min distance, nút Generate |
| **LNS2 Controls** | Nút Run LNS2 |
| **Animation** | Play/Stop buttons, thanh progress |
| **Recording** | Nút Record Video |

#### 2.5.3 Điều Khiển

| Phím/Thao tác | Chức năng |
|---------------|-----------|
| 🖱️ Scroll | Zoom in/out |
| 🖱️ Kéo thả | Di chuyển bản đồ |
| `R` | Reset view |
| `F` | Fit to window |
| `Space` | Play/Pause animation |
| `ESC` | Thoát |

---

### 2.6 Module Ghi Video

**File**: [video_record.py](../tools/video_record.py)

```python
from tools.video_record import VideoRecorder

recorder = VideoRecorder(output_file, fps=15)
for timestep in range(makespan):
    # Render frame
    screen.fill(BG_COLOR)
    map_renderer.draw(screen)
    pygame.display.flip()
    
    # Add to video
    recorder.add_frame(screen)

recorder.save()
```

---

## 3. Các Bản Đồ Có Sẵn

Dự án có **5 bản đồ** trong thư mục `Map/`:

| # | Tên File | Kích thước | Mô tả |
|---|----------|------------|-------|
| 1 | [w_woundedcoast_map1.map](../Map/w_woundedcoast_map1.map) | 642×578 | Bản đồ lớn nhất (~371KB) |
| 2 | [den520d_map4.map](../Map/den520d_map4.map) | 256×257 | Bản đồ trung bình (~66KB) |
| 3 | [lak303d_map2.map](../Map/lak303d_map2.map) | 194×194 | Bản đồ trung bình (~38KB) |
| 4 | [ht_chantry_map5.map](../Map/ht_chantry_map5.map) | 162×141 | Bản đồ nhỏ (~23KB) |
| 5 | [den312d_map3.map](../Map/den312d_map3.map) | 65×81 | Bản đồ nhỏ nhất (~5KB) |

---

## 4. Videos Đã Ghi

Dự án đã có **10 video** trong thư mục `result_record/`. Dưới đây là danh sách video được phân loại theo map tương ứng:

### 4.1 Videos cho Map `den312d_map3`

| Video | Agents | Kích thước |
|-------|--------|------------|
| [den312d_map3_20260110_230749.mp4](../result_record/den312d_map3_20260110_230749.mp4) | - | 2.0 MB |
| [den312d_map3_agents20_20251205_040700.mp4](../result_record/den312d_map3_agents20_20251205_040700.mp4) | 20 | 4.5 MB |
| [den312d_map3_agents20_20251205_043030.mp4](../result_record/den312d_map3_agents20_20251205_043030.mp4) | 20 | 3.8 MB |
| [den312d_map3_agents20_20251205_045115.mp4](../result_record/den312d_map3_agents20_20251205_045115.mp4) | 20 | 3.7 MB |

### 4.2 Videos cho Map `ht_chantry_map5`

| Video | Agents | Kích thước |
|-------|--------|------------|
| [ht_chantry_map5_agents20_20251205_045012.mp4](../result_record/ht_chantry_map5_agents20_20251205_045012.mp4) | 20 | 8.7 MB |

### 4.3 Videos Demo Khác

| Video | Kích thước | Ghi chú |
|-------|------------|--------|
| [my_video.mp4](../result_record/my_video.mp4) | 3.9 MB | Video demo |
| [perfect_demo.mp4](../result_record/perfect_demo.mp4) | 8.6 MB | Demo hoàn chỉnh |
| [perfect_demo1.mp4](../result_record/perfect_demo1.mp4) | 8.6 MB | Demo hoàn chỉnh |
| [perfect_demo2.mp4](../result_record/perfect_demo2.mp4) | 8.6 MB | Demo hoàn chỉnh |
| [perfect_demo3.mp4](../result_record/perfect_demo3.mp4) | 8.6 MB | Demo hoàn chỉnh |

> **Lưu ý**: Các map `den520d_map4`, `lak303d_map2`, và `w_woundedcoast_map1` chưa có video demo. Bạn có thể tạo bằng lệnh:
> ```bash
> python3 tools/demo_lns2_full.py --map <tên_map> --agents 20 --record
> ```

---

## 5. Hướng Dẫn Sử Dụng

### 5.1 Chạy Viewer Tích Hợp

```bash
# Activate virtual environment
source lns2env/bin/activate

# Chạy với bản đồ bất kỳ
python3 tools/lns2_viewer.py --map Map/den312d_map3.map

# Với các tham số tùy chỉnh
python3 tools/lns2_viewer.py \
    --map Map/den312d_map3.map \
    --agents 20 \
    --min_dist 10 \
    --time_limit 60.0
```

### 5.2 Quy Trình Sử Dụng

1. **Mở map**: Chạy lệnh với `--map`
2. **Sinh agents**: Nhập số agents và min distance, nhấn "Generate Agents"
3. **Chạy LNS2**: Nhấn "Run LNS2" để tìm đường đi
4. **Xem animation**: Nhấn "Play" để xem agents di chuyển
5. **Ghi video** (optional): Nhấn "Record Video" để lưu animation

### 5.3 Tự Động Chạy và Ghi Video

```bash
python3 tools/lns2_viewer.py \
    --map Map/den312d_map3.map \
    --agents 20 \
    --auto_run \
    --record \
    --video_fps 15
```

---

## 6. Command-Line Arguments Chi Tiết

### 6.1 Tổng Quan Các Tham Số

Dự án cung cấp nhiều tham số command-line để điều chỉnh thuật toán. Dưới đây là bảng tổng hợp:

#### Tham Số Bản Đồ (Map Parameters)

| Tham số | Kiểu | Mặc định | Mô tả |
|---------|------|----------|-------|
| `--map`, `-m` | string | `den312d_map3.map` | File map trong thư mục `Map/` hoặc đường dẫn đầy đủ |

#### Tham Số Agent (Agent Parameters)

| Tham số | Kiểu | Mặc định | Mô tả |
|---------|------|----------|-------|
| `--agents`, `-n` | int | `20` | Số lượng agents (phải ≤ walkable_cells/2) |
| `--min_dist` | int | `10` | Khoảng cách tối thiểu Manhattan giữa start và goal |
| `--seed` | int | `42` | Random seed để sinh agents (reproducibility) |

#### Tham Số LNS2 Algorithm

| Tham số | Kiểu | Mặc định | Mô tả |
|---------|------|----------|-------|
| `--lns2_seed` | int | `1234` | Random seed cho thuật toán LNS2 |
| `--time_limit` | float | `30.0` | Thời gian tối đa chạy LNS2 (giây) |
| `--local_agents` | int | `8` | Số agents được chọn để replan mỗi iteration |

#### Tham Số Visualization

| Tham số | Kiểu | Mặc định | Mô tả |
|---------|------|----------|-------|
| `--color` | string | `auto` | Màu agents: `auto`, `red`, `blue`, `green`, `yellow`, `cyan`, `magenta` |
| `--cell_size` | int | `None` (auto) | Kích thước ô (pixel), `None` = tự động scale |
| `--animation_speed` | int | `10` | Tốc độ animation (frames per timestep), cao = chậm |
| `--no_lns2` | flag | - | Chỉ hiển thị agents mà không chạy LNS2 |

#### Tham Số Video Recording

| Tham số | Kiểu | Mặc định | Mô tả |
|---------|------|----------|-------|
| `--record` | flag | - | Ghi video thay vì hiển thị real-time |
| `--output` | string | `auto` | Tên file video output (`.mp4` hoặc `.gif`) |
| `--video_fps` | int | `10` | FPS của video (khuyến nghị: 5-30) |
| `--video_backend` | string | `auto` | Backend ghi video: `auto`, `opencv`, `imageio`, `pillow` |

---

### 6.2 Giá Trị Khuyến Nghị

#### Số Agents (`--agents`)

| Mục đích | Giá trị | Ghi chú |
|----------|---------|---------|
| Test nhanh | 5-10 | Chạy nhanh, dễ debug |
| Demo | 20-30 | Cân bằng giữa hiệu ứng và performance |
| Benchmark | 50-100 | Cần `time_limit` lớn hơn |

#### Khoảng Cách (`--min_dist`)

| Kích thước Map | Giá trị | Ghi chú |
|----------------|---------|---------|
| Map nhỏ (<100×100) | 10-20 | Ví dụ: `den312d_map3.map` |
| Map vừa (100-300) | 20-40 | Ví dụ: `lak303d_map2.map` |
| Map lớn (>300) | 40-100 | Ví dụ: `w_woundedcoast_map1.map` |

#### Thời Gian Giới Hạn (`--time_limit`)

| Số Agents | Giá trị | Ghi chú |
|-----------|---------|---------|
| ≤20 agents | 30s | Đủ cho hầu hết trường hợp |
| 20-50 agents | 60s | Cần thêm thời gian |
| >50 agents | 120s+ | Có thể cần nhiều hơn |

#### Tốc Độ Animation (`--animation_speed`)

| Tốc độ | Giá trị | Ghi chú |
|--------|---------|---------|
| Nhanh | 3-5 | Test nhanh |
| Vừa | 8-12 | Demo bình thường |
| Chậm | 15-20 | Quan sát chi tiết |

#### Local Agents (`--local_agents`)

| Giá trị | Đặc điểm |
|---------|----------|
| 5-8 | Nhanh, nhưng kém tối ưu |
| 8-12 | Cân bằng (khuyến nghị) |
| 12-20 | Chậm, nhưng tối ưu hơn |

---

### 6.3 Các Use Cases Phổ Biến

#### 1. Test Nhanh
```bash
python3 tools/demo_lns2_full.py --agents 10 --animation_speed 5
```

#### 2. Demo Ấn Tượng
```bash
python3 tools/demo_lns2_full.py --agents 50 --color auto
```

#### 3. Debugging
```bash
python3 tools/demo_lns2_full.py --agents 5 --cell_size 20 --animation_speed 15
```

#### 4. Benchmark Performance
```bash
python3 tools/demo_lns2_full.py --agents 100 --time_limit 120
```

#### 5. Chỉ Xem Agents (Không Chạy LNS2)
```bash
python3 tools/demo_lns2_full.py --agents 20 --no_lns2
```

#### 6. Ghi Video Đơn Giản
```bash
python3 tools/demo_lns2_full.py --agents 20 --record
```

#### 7. Ghi Video Với Tùy Chọn
```bash
python3 tools/demo_lns2_full.py \
  --map den520d_map4.map \
  --agents 30 \
  --record \
  --output my_video.mp4 \
  --video_fps 15
```

---

### 6.4 Ví Dụ Lệnh Đầy Đủ

#### Chạy Với Tất Cả Tham Số

```bash
python3 tools/demo_lns2_full.py \
    --map den312d_map3.map \       # File bản đồ
    --agents 25 \                   # 25 agents
    --min_dist 10 \                 # Khoảng cách min 10 ô
    --seed 42 \                     # Seed sinh agents
    --lns2_seed 1234 \              # Seed cho LNS2
    --time_limit 60.0 \             # Giới hạn 60 giây
    --local_agents 8 \              # 8 agents replan mỗi lần
    --color auto \                  # Màu tự động
    --animation_speed 10            # Tốc độ vừa
```

#### Batch Test Với Nhiều Số Agents

```bash
for n in 10 20 30 40 50; do
  echo "Testing $n agents..."
  python3 tools/demo_lns2_full.py --agents $n --time_limit 60
done
```

#### Test Với Nhiều Seeds Khác Nhau

```bash
for seed in 1 2 3 4 5; do
  python3 tools/demo_lns2_full.py --seed $seed --lns2_seed $seed
done
```

---

### 6.5 Xem Help

```bash
# Xem tất cả options của demo script
python3 tools/demo_lns2_full.py --help

# Xem options của lns2_viewer
python3 tools/lns2_viewer.py --help
```

---

## 7. API Input/Output

### 7.1 Input Format

```python
# Obstacle Map (0=walkable, 1=obstacle)
obs_map = [[0 if cell == '.' else 1 for cell in row] for row in grid]

# Start/Goal Positions (row, col) = (y, x)
start_poss = [(1, 1), (1, 3), (3, 1)]
goal_poss = [(3, 3), (3, 1), (1, 3)]

# Parameters
num_agents = 20
seed = 1234
time_limit = 30.0
local_agents = 8
```

### 7.2 Output Format

```python
# Paths: List of (row, col) tuples for each agent
paths = [
    [(1, 1), (1, 2), (2, 2), (3, 2), (3, 3)],  # Agent 0
    [(1, 3), (2, 3), (3, 3), (3, 2), (3, 1)],  # Agent 1
    ...
]

# Metrics
success = True
num_collisions = 0
makespan = 108         # Max path length
runtime = 2.145        # Seconds
```

---

## 8. Yêu Cầu Hệ Thống

| Thành phần | Yêu cầu |
|------------|---------|
| Python | 3.x |
| pygame | Cài đặt: `pip install pygame` |
| opencv-python | Để ghi video: `pip install opencv-python` |
| LNS2 module | Đã build trong `lns2/build/my_lns2.so` |

---

## 9. Troubleshooting

| Lỗi | Giải pháp |
|-----|-----------|
| Không đủ walkable cells | Giảm `--agents` hoặc `--min_dist` |
| LNS2 module không có | Build LNS2 hoặc dùng `--no_lns2` |
| pygame not found | `pip install pygame` |
| LNS2 chạy lâu | Tăng `--time_limit` hoặc giảm `--agents` |
| Animation chậm | Giảm `--animation_speed` |
| Cửa sổ quá nhỏ | Tăng `--cell_size` |
| Video không tạo được | Cài `pip install opencv-python` hoặc `imageio` |

---

## 10. Tài Liệu Tham Khảo

Các file tài liệu trong thư mục `adds/`:

| File | Nội dung |
|------|----------|
| [SUMMARY.md](./SUMMARY.md) | Tóm tắt toàn bộ hệ thống |
| [CHEATSHEET.md](./CHEATSHEET.md) | Quick reference các lệnh |
| [LNS2_RL_INPUT_OUTPUT.md](./LNS2_RL_INPUT_OUTPUT.md) | Specification chi tiết I/O |
| [LNS2_INTEGRATION_GUIDE.md](./LNS2_INTEGRATION_GUIDE.md) | Hướng dẫn tích hợp |
| [ENHANCED_VIEWER_GUIDE.md](./ENHANCED_VIEWER_GUIDE.md) | Hướng dẫn sử dụng viewer |
| [VIDEO_RECORDING_GUIDE.md](./VIDEO_RECORDING_GUIDE.md) | Hướng dẫn ghi video |

---

**Ngày tạo báo cáo**: 2026-01-10  
**Cập nhật lần cuối**: 2026-01-10  
**Dự án**: LNS2-RL  
