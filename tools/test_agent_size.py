#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script để xem agents với kích thước mới (to hơn, dễ nhìn hơn)
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_agent_sizes():
    """Test với các cell_size khác nhau để xem agents"""
    
    print("=" * 70)
    print("TEST KÍCH THƯỚC AGENTS")
    print("=" * 70)
    print()
    print("Sau khi fix, agents sẽ lớn hơn và dễ nhìn hơn:")
    print()
    print("Công thức mới:")
    print("  - Agent radius: max(cell_size // 2 + 2, 4)")
    print("  - Goal radius:  max(cell_size // 2, 3)")
    print("  - Border width: max(2, cell_size // 10)")
    print()
    print("So sánh:")
    print()
    print("| Cell Size | Old Radius | New Radius | Tăng |")
    print("|-----------|------------|------------|------|")
    
    for cell_size in [2, 5, 10, 15, 20]:
        old_radius = cell_size // 2 - 2
        new_radius = max(cell_size // 2 + 2, 4)
        increase = new_radius - old_radius if old_radius > 0 else new_radius
        print(f"| {cell_size:9d} | {old_radius:10d} | {new_radius:10d} | +{increase:4d} |")
    
    print()
    print("=" * 70)
    print("ĐỀ XUẤT CÁCH CHẠY")
    print("=" * 70)
    print()
    print("1. Map nhỏ - cell_size lớn (xem rõ từng agent):")
    print("   python3 tools/demo_lns2_full.py --agents 10 --cell_size 20")
    print()
    print("2. Map vừa - cell_size trung bình:")
    print("   python3 tools/demo_lns2_full.py --agents 20 --cell_size 10")
    print()
    print("3. Map lớn - auto cell_size (agents vẫn to hơn trước):")
    print("   python3 tools/demo_lns2_full.py --agents 30")
    print()
    print("4. Để xem thật rõ:")
    print("   python3 tools/demo_lns2_full.py --agents 5 --cell_size 30")
    print()
    print("=" * 70)
    print("THAY ĐỔI CHÍNH")
    print("=" * 70)
    print()
    print("✅ Agent radius tăng: cell_size//2-2 → cell_size//2+2")
    print("✅ Viền đen dày hơn: 2px → max(2, cell_size//10)")
    print("✅ Goal circle lớn hơn: cell_size//3 → cell_size//2")
    print("✅ Áp dụng cho cả map_loader_interactive.py và visualize_lns2.py")
    print()
    print("Kết quả: Agents to hơn, dễ nhìn hơn, nổi bật hơn trên map!")
    print()


if __name__ == "__main__":
    test_agent_sizes()
