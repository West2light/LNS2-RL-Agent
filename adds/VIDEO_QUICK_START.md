# 🎬 VIDEO RECORDING - QUICK START

## ✅ Đã Tích Hợp Thành Công!

Video recording đã được tích hợp vào `tools/demo_lns2_full.py`. Bạn có thể ghi video từ animation LNS2+RL một cách dễ dàng.

---

## 🚀 SỬ DỤNG NHANH

### 1. Ghi Video Đơn Giản
```bash
python3 tools/demo_lns2_full.py --map den312d_map3.map --agents 20 --record
```

**Kết quả:**
```
✅ Video đã lưu thành công!
📁 Đường dẫn: /home/user/projects/LNS2-RL/lns2_animation.mp4
🔗 Link: file:///home/user/projects/LNS2-RL/lns2_animation.mp4
💾 Kích thước: 3.5 MB
```

### 2. Ghi Video Tùy Chỉnh
```bash
python3 tools/demo_lns2_full.py \
  --map den312d_map3.map \
  --agents 30 \
  --record \
  --output my_demo.mp4 \
  --video_fps 15 \
  --cell_size 20
```

### 3. Test Video Recording
```bash
./test_video_record.sh
```

---

## 📋 CÀI ĐẶT BACKEND

**Chọn 1 trong 3:**

```bash
# Option 1: OpenCV (Khuyến nghị - Nhanh, chất lượng cao)
pip install opencv-python

# Option 2: imageio (Dễ dùng, hỗ trợ GIF)
pip install imageio imageio-ffmpeg

# Option 3: Pillow (Chỉ GIF, nhẹ)
pip install Pillow
```

---

## 🎯 CÁC THAM SỐ VIDEO

| Tham số | Mô tả | Mặc định |
|---------|-------|----------|
| `--record` | Bật chế độ ghi video | False |
| `--output` | Tên file output | `lns2_animation.mp4` |
| `--video_fps` | Frames per second | 10 |
| `--video_backend` | Backend (opencv/imageio/pillow/auto) | auto |

---

## 📊 WORKFLOW ĐẦY ĐỦ

```
Input: Map + Agents
       ↓
    Run LNS2
       ↓
  Generate Paths
       ↓
 Record Animation → video_record.py
       ↓
   MP4/GIF File
       ↓
  🔗 File Link
```

---

## 🎨 USE CASES

### Demo Video (10 FPS)
```bash
python3 tools/demo_lns2_full.py --agents 20 --record --video_fps 10
```
→ Rõ ràng, dễ quan sát chi tiết

### Smooth Video (30 FPS)
```bash
python3 tools/demo_lns2_full.py --agents 20 --record --video_fps 30
```
→ Mượt mà, chuyên nghiệp

### GIF for Sharing
```bash
python3 tools/demo_lns2_full.py --agents 15 --record \
  --output share.gif --video_backend imageio
```
→ Dễ chia sẻ web/social media

---

## 📁 FILES LIÊN QUAN

- `tools/demo_lns2_full.py` - Main script (đã tích hợp video)
- `tools/video_record.py` - Video recording module
- `test_video_record.sh` - Test script
- `VIDEO_RECORDING_GUIDE.md` - Hướng dẫn chi tiết

---

## 🔗 OUTPUT LINK

Sau khi ghi video, bạn sẽ nhận được:

1. **Đường dẫn file**: `/path/to/video.mp4`
2. **File link**: `file:///path/to/video.mp4` (click để mở)
3. **Kích thước**: `3.5 MB`

### Mở video:
```bash
# Linux
xdg-open lns2_animation.mp4

# Mac
open lns2_animation.mp4

# Windows
start lns2_animation.mp4

# VLC Player
vlc lns2_animation.mp4
```

---

## 💡 TIPS

1. **FPS thấp (5-10)**: Dễ quan sát chi tiết paths
2. **FPS cao (20-30)**: Video mượt, đẹp mắt
3. **GIF**: Dùng cho presentation/sharing
4. **MP4**: Dùng cho lưu trữ (size nhỏ hơn)

---

## ✅ CHECKLIST

- [x] Tích hợp video_record.py
- [x] Cập nhật demo_lns2_full.py
- [x] Thêm --record, --output, --video_fps options
- [x] Hiển thị file link sau khi ghi
- [x] Hỗ trợ MP4, AVI, GIF
- [x] Auto backend selection
- [x] Progress reporting
- [x] Error handling
- [x] Test script (test_video_record.sh)
- [x] Documentation (VIDEO_RECORDING_GUIDE.md)

---

**🎉 Video Recording Đã Sẵn Sàng! Thử ngay:**
```bash
python3 tools/demo_lns2_full.py --agents 20 --record
```
