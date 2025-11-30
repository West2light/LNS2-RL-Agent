#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script để kiểm tra môi trường và dependencies
"""

import sys
import os

def test_imports():
    """Kiểm tra các module có thể import được không"""
    print("=" * 60)
    print("KIỂM TRA DEPENDENCIES")
    print("=" * 60)
    
    # Test pygame
    try:
        import pygame
        print("✓ pygame:", pygame.version.ver)
    except ImportError as e:
        print("✗ pygame: KHÔNG CÓ")
        print(f"  Lỗi: {e}")
        print("  Cài đặt: pip install pygame")
    
    # Test matplotlib
    try:
        import matplotlib
        print("✓ matplotlib:", matplotlib.__version__)
    except ImportError as e:
        print("✗ matplotlib: KHÔNG CÓ")
        print(f"  Lỗi: {e}")
        print("  Cài đặt: pip install matplotlib")
    
    # Test numpy
    try:
        import numpy
        print("✓ numpy:", numpy.__version__)
    except ImportError as e:
        print("✗ numpy: KHÔNG CÓ")
        print(f"  Lỗi: {e}")
        print("  Cài đặt: pip install numpy")
    
    # Test LNS2
    print("\n" + "=" * 60)
    print("KIỂM TRA LNS2 MODULE")
    print("=" * 60)
    
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    try:
        from lns2.build import my_lns2
        print("✓ LNS2 module: SẴN SÀNG")
        print(f"  Module: {my_lns2}")
        
        # Thử tạo một instance nhỏ
        try:
            obs_map = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
            start_poss = [(0, 0), (2, 2)]
            goal_poss = [(2, 2), (0, 0)]
            lns2_model = my_lns2.MyLns2(1234, obs_map, start_poss, goal_poss, 2, 3, 3)
            print("✓ Có thể tạo LNS2 instance")
        except Exception as e:
            print(f"✗ Không thể tạo LNS2 instance: {e}")
            
    except ImportError as e:
        print("✗ LNS2 module: KHÔNG CÓ")
        print(f"  Lỗi: {e}")
        print("\n  Cần build LNS2 module:")
        print("  1. cd lns2/build")
        print("  2. cmake ..")
        print("  3. make")
    
    # Test map_loader
    print("\n" + "=" * 60)
    print("KIỂM TRA TOOLS MODULE")
    print("=" * 60)
    
    try:
        from tools.map_loader import read_map_file, get_walkable_cells
        print("✓ map_loader: OK")
    except ImportError as e:
        print(f"✗ map_loader: {e}")
    
    try:
        from tools.map_loader_interactive import generate_agents_from_walkable
        print("✓ map_loader_interactive: OK")
    except ImportError as e:
        print(f"✗ map_loader_interactive: {e}")
    
    # Test map files
    print("\n" + "=" * 60)
    print("KIỂM TRA MAP FILES")
    print("=" * 60)
    
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    map_dir = os.path.join(project_root, "Map")
    
    if os.path.exists(map_dir):
        map_files = [f for f in os.listdir(map_dir) if f.endswith('.map')]
        print(f"✓ Tìm thấy {len(map_files)} file .map")
        
        if map_files:
            print("\n  Một số map có sẵn:")
            for i, f in enumerate(map_files[:5]):
                size = os.path.getsize(os.path.join(map_dir, f))
                print(f"    {i+1}. {f} ({size:,} bytes)")
            if len(map_files) > 5:
                print(f"    ... và {len(map_files)-5} files khác")
    else:
        print("✗ Không tìm thấy thư mục Map/")
    
    print("\n" + "=" * 60)
    print("KẾT LUẬN")
    print("=" * 60)
    
    # Kiểm tra có thể chạy demo không
    can_run = True
    issues = []
    
    try:
        import pygame
    except ImportError:
        can_run = False
        issues.append("Thiếu pygame")
    
    try:
        from lns2.build import my_lns2
    except ImportError:
        issues.append("Thiếu LNS2 module (có thể chạy với --no_lns2)")
    
    try:
        from tools.map_loader import read_map_file
    except ImportError:
        can_run = False
        issues.append("Thiếu map_loader")
    
    if can_run:
        print("✓ CÓ THỂ CHẠY DEMO")
        print("\nThử chạy:")
        print("  python tools/demo_lns2_full.py --map den312d_map3.map --agents 10")
        
        if "LNS2" in str(issues):
            print("\nLưu ý: Để chạy LNS2, cần build module trước.")
            print("Hoặc chạy với --no_lns2 để chỉ xem agents:")
            print("  python tools/demo_lns2_full.py --map den312d_map3.map --agents 10 --no_lns2")
    else:
        print("✗ CHƯA THỂ CHẠY DEMO")
        print("\nVấn đề:")
        for issue in issues:
            print(f"  - {issue}")
    
    print()


if __name__ == "__main__":
    test_imports()
