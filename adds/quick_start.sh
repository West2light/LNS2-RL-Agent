#!/bin/bash
# quick_start.sh - Script nhanh để chạy demo

echo "=================================="
echo "   LNS2+RL QUICK START"
echo "=================================="
echo ""

# Kiểm tra python
if ! command -v python3 &> /dev/null; then
    echo "❌ Lỗi: python3 không được cài đặt"
    exit 1
fi

echo "1. Test môi trường..."
python3 tools/test_environment.py
echo ""

echo "2. Nhấn Enter để chạy demo với 10 agents (hoặc Ctrl+C để thoát)..."
read

echo "3. Đang chạy demo..."
python3 tools/demo_lns2_full.py --map den312d_map3.map --agents 10 --animation_speed 8

echo ""
echo "=================================="
echo "   HOÀN THÀNH!"
echo "=================================="
echo ""
echo "Thử các lệnh khác:"
echo "  - Nhiều agents hơn:"
echo "    python3 tools/demo_lns2_full.py --agents 30"
echo ""
echo "  - Map khác:"
echo "    python3 tools/demo_lns2_full.py --map den520d_map4.map --agents 20"
echo ""
echo "  - Xem hướng dẫn đầy đủ:"
echo "    cat GUIDE_AGENTS.md"
echo ""
