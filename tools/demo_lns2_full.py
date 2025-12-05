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
    draw_map_with_agents,
    run_lns2_on_map
)
from tools.video_record import create_lns2_video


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
    
    # 🎬 Tham số video recording
    parser.add_argument("--record", action="store_true",
                       help="Ghi video animation thay vì hiển thị real-time")
    parser.add_argument("--output", type=str, default="auto",
                       help="Tên file video output ('auto' = tự động đặt tên theo map)")
    parser.add_argument("--video_fps", type=int, default=10,
                       help="FPS của video (mặc định: 10)")
    parser.add_argument("--video_backend", type=str, default="auto",
                       choices=['auto', 'opencv', 'imageio', 'pillow'],
                       help="Backend để ghi video (auto/opencv/imageio/pillow)")
    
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
    
    # ========== BƯỚC 5: GHI VIDEO HOẶC HIỂN THỊ ==========
    if args.record:
        # 🎬 GHI VIDEO
        print("\n" + "=" * 70)
        print("BƯỚC 5: GHI VIDEO LNS2+RL ANIMATION")
        print("=" * 70)
        
        if not args.no_lns2:
            print("\n  🔄 Đang chạy LNS2...")
            try:
                paths, success, num_collisions, makespan, runtime = run_lns2_on_map(
                    grid, agents,
                    seed=args.lns2_seed,
                    time_limit=args.time_limit,
                    local_agents=args.local_agents
                )
                
                if success:
                    print(f"  ✓ LNS2 thành công!")
                    print(f"    - Collisions: {num_collisions}")
                    print(f"    - Makespan: {makespan}")
                    print(f"    - Runtime: {runtime:.2f}s")
                else:
                    print(f"  ⚠ LNS2 không tìm được solution hoàn hảo")
                    print(f"    - Collisions còn lại: {num_collisions}")
                    if num_collisions > 0:
                        print(f"    ⚠ Video sẽ có collision!")
            except Exception as e:
                print(f"  ❌ Lỗi khi chạy LNS2: {e}")
                import traceback
                traceback.print_exc()
                return 1
        else:
            paths = None
            print("\n  ⚠ Chế độ --no_lns2: Video chỉ hiển thị start/goal")
        
        # 🎥 GHI VIDEO
        # Tự động đặt tên file nếu output="auto"
        if args.output == "auto":
            from datetime import datetime
            map_name = os.path.splitext(os.path.basename(map_path))[0]
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Xác định extension dựa vào backend
            if args.video_backend == 'pillow':
                ext = '.gif'
            elif args.video_backend == 'auto':
                # Auto: ưu tiên MP4 nếu có opencv, ngược lại GIF
                try:
                    import cv2
                    ext = '.mp4'
                except ImportError:
                    ext = '.gif'
            else:
                ext = '.mp4'
            
            output_file = f"{map_name}_agents{args.agents}_{timestamp}{ext}"
        else:
            output_file = args.output
        
        print(f"\n  📹 Đang ghi video...")
        print(f"    - Output: {output_file}")
        print(f"    - FPS: {args.video_fps}")
        print(f"    - Backend: {args.video_backend}")
        
        try:
            video_path = create_lns2_video(
                grid=grid,
                paths=paths,
                agents_data=agents,
                output_file=output_file,
                fps=args.video_fps,
                cell_size=args.cell_size,
                backend=args.video_backend
            )
            
            print(f"\n  ✅ Video đã lưu thành công!")
            print(f"  📁 Đường dẫn: {video_path}")
            print(f"  🔗 Link: file://{video_path}")
            
            # Thông tin file
            if os.path.exists(video_path):
                file_size = os.path.getsize(video_path)
                if file_size < 1024 * 1024:
                    size_str = f"{file_size / 1024:.1f} KB"
                else:
                    size_str = f"{file_size / (1024 * 1024):.1f} MB"
                print(f"  💾 Kích thước: {size_str}")
                
        except Exception as e:
            print(f"❌ Lỗi khi ghi video: {e}")
            import traceback
            traceback.print_exc()
            return 1
    
    else:
        # 🖥️ HIỂN THỊ REAL-TIME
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
