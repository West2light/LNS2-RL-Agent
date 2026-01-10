# Enhanced Map Viewer - Hướng Dẫn Sử Dụng

## Giới Thiệu

Enhanced Map Viewer là công cụ hiển thị bản đồ hiện đại với giao diện đẹp, hỗ trợ zoom/pan và hiển thị thông tin chi tiết.

## Yêu Cầu

```bash
# Cài đặt pygame (nếu chưa có)
pip install pygame
```

## Cách Chạy

### Sử dụng Virtual Environment (Khuyến nghị)

```bash
# Activate virtual environment trước
source lns2env/bin/activate

# Chạy viewer với bản đồ
python3 tools/enhanced_map_viewer.py --map Map/den312d_map3.map
```

### Các Maps Có Sẵn

| Map | Kích thước | Lệnh chạy |
|-----|-----------|-----------|
| `den312d_map3.map` | 65×81 | `python3 tools/enhanced_map_viewer.py --map Map/den312d_map3.map` |
| `ht_chantry_map5.map` | 162×141 | `python3 tools/enhanced_map_viewer.py --map Map/ht_chantry_map5.map` |
| `lak303d_map2.map` | 194×194 | `python3 tools/enhanced_map_viewer.py --map Map/lak303d_map2.map` |
| `den520d_map4.map` | 256×257 | `python3 tools/enhanced_map_viewer.py --map Map/den520d_map4.map` |
| `w_woundedcoast_map1.map` | 642×578 | `python3 tools/enhanced_map_viewer.py --map Map/w_woundedcoast_map1.map` |

## Điều Khiển

| Thao tác | Chức năng |
|----------|-----------|
| 🖱️ Scroll | Zoom in/out |
| 🖱️ Kéo thả | Di chuyển bản đồ |
| ⌨️ `R` | Reset view về mặc định |
| ⌨️ `F` | Fit bản đồ vào cửa sổ |
| ⌨️ `ESC` | Thoát |

## Tính Năng

- **Cửa sổ cố định 1600×900**: Tất cả maps được scale tự động
- **Info Panel**: Hiển thị thông tin chi tiết về map
- **Zoom/Pan**: Hỗ trợ phóng to và di chuyển mượt mà
- **Dark Theme**: Giao diện tối hiện đại
- **Legend**: Chú thích màu sắc cho các loại ô

## Troubleshooting

### Lỗi "No module named 'pygame'"
```bash
pip install pygame
# hoặc
pip3 install pygame
```

### Map không hiển thị
Kiểm tra đường dẫn file `.map` có đúng không.
