#!/bin/bash
# test_video_record.sh - Script test video recording

echo "🎬 Testing Video Recording for LNS2+RL"
echo "========================================"
echo ""

# Kiểm tra dependencies
echo "📦 Checking dependencies..."

if python3 -c "import cv2" 2>/dev/null; then
    echo "  ✅ OpenCV available"
    BACKEND="opencv"
elif python3 -c "import imageio" 2>/dev/null; then
    echo "  ✅ imageio available"
    BACKEND="imageio"
elif python3 -c "from PIL import Image" 2>/dev/null; then
    echo "  ✅ Pillow available (GIF only)"
    BACKEND="pillow"
else
    echo "  ❌ No video backend found!"
    echo ""
    echo "Please install one:"
    echo "  pip install opencv-python        (recommended)"
    echo "  pip install imageio imageio-ffmpeg"
    echo "  pip install Pillow"
    exit 1
fi

echo ""
echo "📹 Recording test video with $BACKEND backend..."
echo ""

# Test 1: Ghi video nhỏ (10 agents)
python3 tools/demo_lns2_full.py \
  --map den312d_map3.map \
  --agents 10 \
  --record \
  --output test_video.mp4 \
  --video_fps 10 \
  --video_backend $BACKEND

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Test thành công!"
    echo ""
    
    if [ -f "test_video.mp4" ]; then
        FILE_SIZE=$(du -h test_video.mp4 | cut -f1)
        echo "📁 File info:"
        echo "  - Name: test_video.mp4"
        echo "  - Size: $FILE_SIZE"
        echo "  - Path: $(pwd)/test_video.mp4"
        echo ""
        echo "🔗 Link: file://$(pwd)/test_video.mp4"
        echo ""
        echo "Để xem video:"
        echo "  Linux: xdg-open test_video.mp4"
        echo "  Mac:   open test_video.mp4"
        echo "  Or:    vlc test_video.mp4"
    fi
else
    echo ""
    echo "❌ Test failed!"
    exit 1
fi
