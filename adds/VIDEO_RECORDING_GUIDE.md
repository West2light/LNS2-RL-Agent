# 🎬 HƯỚNG DẪN GHI VIDEO LNS2+RL

## 📋 CÀI ĐÁT

### Option 1: OpenCV (Khuyến nghị)
```bash
pip install opencv-python
```

### Option 2: imageio
```bash
pip install imageio imageio-ffmpeg
```

### Option 3: Pillow (chỉ GIF)
```bash
pip install Pillow
```

---

## 🚀 CÁCH SỬ DỤNG

### 1. Ghi Video MP4 (Cơ bản)

```bash
python3 tools/demo_lns2_full.py \
  --map den312d_map3.map \
  --agents 20 \
  --record
```

**Output:**
- File: `lns2_animation.mp4`
- Link: `file:///path/to/lns2_animation.mp4`

---

### 2. Ghi Video Với Tên File Tùy Chỉnh

```bash
python3 tools/demo_lns2_full.py \
  --map den312d_map3.map \
  --agents 30 \
  --record \
  --output my_demo.mp4 \
  --video_fps 15
```

**Output:**
- File: `my_demo.mp4`
- FPS: 15 frames/second
- Link sẽ được hiển thị trong console

---

### 3. Ghi GIF Animation

```bash
python3 tools/demo_lns2_full.py \
  --map den312d_map3.map \
  --agents 15 \
  --record \
  --output demo.gif \
  --video_fps 10 \
  --video_backend imageio
```

---

### 4. Video Chất Lượng Cao

```bash
python3 tools/demo_lns2_full.py \
  --map den520d_map4.map \
  --agents 50 \
  --record \
  --output high_quality.mp4 \
  --video_fps 30 \
  --cell_size 15 \
  --time_limit 60.0
```

---

## 📊 THAM SỐ VIDEO

| Tham số | Mặc định | Mô tả |
|---------|----------|-------|
| `--record` | - | Bật chế độ ghi video |
| `--output` | `lns2_animation.mp4` | Tên file output |
| `--video_fps` | 10 | Frames per second |
| `--video_backend` | `auto` | Backend: auto/opencv/imageio/pillow |
| `--cell_size` | auto | Kích thước ô (px) |

---

## 📁 OUTPUT

### Thông tin được hiển thị:

```
✅ Video đã lưu thành công!
📁 Đường dẫn: /home/user/projects/LNS2-RL/lns2_animation.mp4
🔗 Link: file:///home/user/projects/LNS2-RL/lns2_animation.mp4
💾 Kích thước: 3.5 MB
```

### Mở video:

**Linux/Mac:**
```bash
xdg-open lns2_animation.mp4  # Linux
open lns2_animation.mp4       # Mac
```

**Windows:**
```bash
start lns2_animation.mp4
```

**Hoặc click vào link `file://...` trong terminal**

---

## 🎯 USE CASES

### Demo Presentation
```bash
python3 tools/demo_lns2_full.py \
  --map den312d_map3.map \
  --agents 20 \
  --record \
  --output presentation.mp4 \
  --video_fps 10
```
→ Video rõ ràng, dễ quan sát (10 FPS)

### Research Video
```bash
python3 tools/demo_lns2_full.py \
  --map large_map.map \
  --agents 50 \
  --record \
  --output research.mp4 \
  --video_fps 30 \
  --time_limit 120
```
→ Video mượt mà, chuyên nghiệp (30 FPS)

### Share Online (GIF)
```bash
python3 tools/demo_lns2_full.py \
  --map den312d_map3.map \
  --agents 15 \
  --record \
  --output share.gif \
  --video_fps 8 \
  --video_backend imageio
```
→ GIF dễ chia sẻ trên web/social media

---

## 🔧 TROUBLESHOOTING

### Lỗi: "No module named 'cv2'"
```bash
pip install opencv-python
```

### Lỗi: Video không mở được
- Thử VLC player: `sudo apt install vlc`
- Hoặc MPV: `sudo apt install mpv`

### File size quá lớn
- Giảm FPS: `--video_fps 8`
- Giảm cell_size: `--cell_size 10`
- Dùng MP4 thay vì GIF

### Video bị lag
- Giảm số agents: `--agents 15`
- Giảm FPS: `--video_fps 10`

---

## 💡 TIPS

1. **Để xem nhanh**: Dùng FPS 5-10
2. **Để video mượt**: Dùng FPS 20-30
3. **Để chia sẻ**: Dùng GIF với imageio
4. **Để lưu trữ**: Dùng MP4 với opencv

5. **Batch recording:**
```bash
for agents in 10 20 30; do
  python3 tools/demo_lns2_full.py \
    --map den312d_map3.map \
    --agents $agents \
    --record \
    --output "video_${agents}agents.mp4"
done
```

---

## ✅ WORKFLOW ĐẦY ĐỦ

```bash
# 1. Ghi video
python3 tools/demo_lns2_full.py \
  --map den312d_map3.map \
  --agents 20 \
  --record \
  --output demo.mp4

# 2. Kiểm tra file
ls -lh demo.mp4

# 3. Mở video
xdg-open demo.mp4

# 4. (Optional) Nén video
ffmpeg -i demo.mp4 -vcodec libx264 -crf 28 demo_compressed.mp4
```

---

## 📹 SO SÁNH FORMAT

| Format | Size | Quality | Speed | Compatibility |
|--------|------|---------|-------|---------------|
| **MP4** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **AVI** | ⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **GIF** | ⭐ | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐⭐ |

**Khuyến nghị: MP4 với backend opencv**

---

**Happy Recording! 🎬**
