#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo hoàn chỉnh: Đọc map → Sinh agents → Chạy LNS2+RL → Visualization
"""

import os
import sys
import argparse

# Thêm thư mục gốc vào path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.map_loader import read_map_file, get_walkable_cells
from tools.map_loader_interactive import (
    generate_agents_from_walkable,
    generate_agent_colors,
    draw_map_with_agents
)


def main():
    """Demo đầy đủ quy trình LNS2+RL"""
    parser = argparse.ArgumentParser(description="Demo LNS2+RL: Đọc map → Sinh agents → Chạy thuật toán → Visualization")
    
    # Tham số map
    parser.add_argument("--map", type=str, default="den312d_map3.map",
                       help="Tên file map trong thư mục Map/ (hoặc đường dẫn đầy đủ)")
    
    # Tham số agents
    parser.add_argument("--agents", type=int, default=20,
                       help="Số lượng agents (mặc định: 20)")
    parser.add_argument("--min_dist", type=int, default=10,
                       help="Khoảng cách tối thiểu giữa start và goal (manhattan)")
    parser.add_argument("--seed", type=int, default=42,
                       help="Random seed để sinh agents")
    
    # Tham số LNS2
    parser.add_argument("--lns2_seed", type=int, default=1234,
                       help="Random seed cho LNS2")
    parser.add_argument("--time_limit", type=float, default=30.0,
                       help="Thời gian tối đa chạy LNS2 (giây)")
    parser.add_argument("--local_agents", type=int, default=8,
                       help="Số agents local để replan trong LNS2")
    
    # Tham số visualization
    parser.add_argument("--color", type=str, default="auto",
                       choices=['auto', 'red', 'blue', 'green', 'yellow', 'cyan', 'magenta'],
                       help="Màu sắc cho agents")
    parser.add_argument("--cell_size", type=int, default=None,
                       help="Kích thước ô (px), None = tự động")
    parser.add_argument("--animation_speed", type=int, default=10,
                       help="Tốc độ animation (frames per timestep)")
    parser.add_argument("--no_lns2", action="store_true",
                       help="Chỉ hiển thị agents mà không chạy LNS2")
    
    args = parser.parse_args()
    
    # ========== BƯỚC 1: ĐỌC MAP ==========
    print("\n" + "=" * 70)
    print("BƯỚC 1: ĐANG ĐỌC MAP...")
    print("=" * 70)
    
    # Xác định đường dẫn map
    map_path = args.map
    if not os.path.isabs(map_path):
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        map_path = os.path.join(project_root, "Map", map_path)
    
    if not os.path.exists(map_path):
        print(f"❌ Lỗi: Không tìm thấy file map: {map_path}")
        print("\nGợi ý: Sử dụng --map <tên_file.map> hoặc đường dẫn đầy đủ")
        return 1
    
    try:
        grid = read_map_file(map_path)
        height = len(grid)
        width = len(grid[0]) if height > 0 else 0
        print(f"✓ Đã đọc map: {os.path.basename(map_path)}")
        print(f"  - Kích thước: {width} x {height}")
        print(f"  - Tổng số ô: {width * height:,}")
    except Exception as e:
        print(f"❌ Lỗi khi đọc map: {e}")
        return 1
    
    # ========== BƯỚC 2: LẤY CÁC Ô WALKABLE ==========
    print("\n" + "=" * 70)
    print("BƯỚC 2: ĐANG LẤY CÁC Ô WALKABLE...")
    print("=" * 70)
    
    walkable_cells = get_walkable_cells(grid)
    print(f"✓ Tìm thấy {len(walkable_cells):,} ô walkable ({len(walkable_cells)/(width*height)*100:.1f}%)")
    
    if len(walkable_cells) < 2 * args.agents:
        print(f"❌ Lỗi: Không đủ ô walkable để sinh {args.agents} agents")
        print(f"   Cần ít nhất {2 * args.agents} ô, chỉ có {len(walkable_cells)} ô")
        print("   Gợi ý: Giảm số agents với --agents <số>")
        return 1
    
    # ========== BƯỚC 3: SINH AGENTS ==========
    print("\n" + "=" * 70)
    print(f"BƯỚC 3: ĐANG SINH {args.agents} AGENTS...")
    print("=" * 70)
    
    try:
        agents = generate_agents_from_walkable(
            walkable_cells,
            n_agents=args.agents,
            min_dist=args.min_dist,
            seed=args.seed
        )
        print(f"✓ Đã sinh {len(agents)} agents thành công!")
        print(f"  - Random seed: {args.seed}")
        print(f"  - Khoảng cách tối thiểu start-goal: {args.min_dist}")
        
        # Hiển thị một số agent mẫu
        print("\n  Một số agents mẫu:")
        for i in range(min(3, len(agents))):
            agent = agents[i]
            sx, sy = agent['start']
            gx, gy = agent['goal']
            dist = abs(sx - gx) + abs(sy - gy)
            print(f"    Agent {i}: Start({sx},{sy}) → Goal({gx},{gy}), dist={dist}")
        if len(agents) > 3:
            print(f"    ... và {len(agents)-3} agents khác")
            
    except Exception as e:
        print(f"❌ Lỗi khi sinh agents: {e}")
        return 1
    
    # ========== BƯỚC 4: TẠO MÀU CHO AGENTS ==========
    print("\n" + "=" * 70)
    print("BƯỚC 4: TẠO MÀU SẮC CHO AGENTS...")
    print("=" * 70)
    
    agent_colors = generate_agent_colors(len(agents), args.color)
    print(f"✓ Đã tạo màu sắc: {args.color}")
    
    # ========== BƯỚC 5: CHẠY LNS2 VÀ VISUALIZATION ==========
    if args.no_lns2:
        print("\n" + "=" * 70)
        print("BƯỚC 5: HIỂN THỊ AGENTS (KHÔNG CHẠY LNS2)")
        print("=" * 70)
        print("⚠ Chế độ: Chỉ hiển thị vị trí start/goal, không có paths")
    else:
        print("\n" + "=" * 70)
        print("BƯỚC 5: CHẠY THUẬT TOÁN LNS2+RL VÀ HIỂN THỊ")
        print("=" * 70)
        print(f"  - LNS2 seed: {args.lns2_seed}")
        print(f"  - Time limit: {args.time_limit}s")
        print(f"  - Local agents: {args.local_agents}")
    
    print(f"\n  - Cell size: {'auto' if args.cell_size is None else f'{args.cell_size}px'}")
    print(f"  - Animation speed: {args.animation_speed} frames/timestep")
    print("\n  Nhấn ESC để thoát visualization...")
    
    try:
        draw_map_with_agents(
            grid=grid,
            agents_data=agents,
            paths=None,
            agent_colors=agent_colors,
            cell_size=args.cell_size,
            animation_speed=args.animation_speed,
            run_lns2=not args.no_lns2
        )
    except Exception as e:
        print(f"❌ Lỗi khi chạy visualization: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    # ========== HOÀN THÀNH ==========
    print("\n" + "=" * 70)
    print("✓ HOÀN THÀNH!")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
