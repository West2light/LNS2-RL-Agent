#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script để test runtime của LNS2 với các trường hợp khác nhau
"""

import os
import sys
import argparse

# Thêm thư mục gốc vào path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.map_loader import read_map_file, get_walkable_cells
from tools.map_loader_interactive import (
    generate_agents_from_walkable,
    run_lns2_on_map
)


def test_runtime_scenarios():
    """Test runtime với các scenarios khác nhau"""
    
    parser = argparse.ArgumentParser(description="Test LNS2 runtime với các scenarios")
    parser.add_argument("--map", type=str, default="den312d_map3.map",
                       help="Tên file map trong thư mục Map/")
    parser.add_argument("--scenario", type=str, default="all",
                       choices=['easy', 'medium', 'hard', 'all'],
                       help="Scenario để test: easy (ít agents), medium, hard (nhiều agents), all")
    
    args = parser.parse_args()
    
    # Xác định đường dẫn map
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    map_path = os.path.join(project_root, "Map", args.map)
    
    if not os.path.exists(map_path):
        print(f"❌ Lỗi: Không tìm thấy file map: {map_path}")
        return 1
    
    # Đọc map
    print("=" * 70)
    print("ĐANG ĐỌC MAP...")
    print("=" * 70)
    grid = read_map_file(map_path)
    walkable_cells = get_walkable_cells(grid)
    height = len(grid)
    width = len(grid[0]) if height > 0 else 0
    
    print(f"✓ Map: {os.path.basename(map_path)}")
    print(f"  - Kích thước: {width} x {height}")
    print(f"  - Walkable cells: {len(walkable_cells)}")
    
    # Định nghĩa các scenarios
    scenarios = {
        'easy': {
            'agents': 10,
            'min_dist': 5,
            'time_limit': 10.0,
            'local_agents': 4,
            'description': 'Easy: 10 agents, min_dist=5'
        },
        'medium': {
            'agents': 30,
            'min_dist': 10,
            'time_limit': 30.0,
            'local_agents': 8,
            'description': 'Medium: 30 agents, min_dist=10'
        },
        'hard': {
            'agents': 50,
            'min_dist': 15,
            'time_limit': 60.0,
            'local_agents': 12,
            'description': 'Hard: 50 agents, min_dist=15'
        }
    }
    
    # Chọn scenarios để test
    if args.scenario == 'all':
        test_scenarios = scenarios
    else:
        test_scenarios = {args.scenario: scenarios[args.scenario]}
    
    results = []
    
    for scenario_name, config in test_scenarios.items():
        print("\n" + "=" * 70)
        print(f"TESTING SCENARIO: {scenario_name.upper()}")
        print(f"  {config['description']}")
        print("=" * 70)
        
        # Kiểm tra xem có đủ walkable cells không
        if len(walkable_cells) < 2 * config['agents']:
            print(f"⚠️  Bỏ qua: Không đủ walkable cells ({len(walkable_cells)} < {2 * config['agents']})")
            continue
        
        # Sinh agents
        try:
            agents = generate_agents_from_walkable(
                walkable_cells,
                n_agents=config['agents'],
                min_dist=config['min_dist'],
                seed=42  # Fixed seed để reproducible
            )
            print(f"✓ Đã sinh {len(agents)} agents")
        except Exception as e:
            print(f"❌ Lỗi khi sinh agents: {e}")
            continue
        
        # Chạy LNS2
        print(f"\n  ⏳ Chạy LNS2 với time_limit={config['time_limit']}s...")
        try:
            paths, success, num_collisions, makespan, runtime = run_lns2_on_map(
                grid, agents,
                seed=1234,
                time_limit=config['time_limit'],
                local_agents=config['local_agents']
            )
            
            result = {
                'scenario': scenario_name,
                'agents': config['agents'],
                'success': success,
                'collisions': num_collisions,
                'makespan': makespan,
                'runtime': runtime,
                'iterations': len(paths) if paths else 0
            }
            results.append(result)
            
            print(f"\n  ✅ Kết quả:")
            print(f"    - Success: {success}")
            print(f"    - Collisions: {num_collisions}")
            print(f"    - Makespan: {makespan}")
            print(f"    - Runtime: {runtime:.3f}s")
            print(f"    - Paths: {len(paths)}")
            
        except Exception as e:
            print(f"❌ Lỗi khi chạy LNS2: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    # Tóm tắt kết quả
    print("\n" + "=" * 70)
    print("TÓM TẮT KẾT QUẢ")
    print("=" * 70)
    
    if results:
        print(f"\n{'Scenario':<12} {'Agents':<8} {'Success':<8} {'Collisions':<12} {'Makespan':<10} {'Runtime (s)':<12}")
        print("-" * 70)
        for r in results:
            print(f"{r['scenario']:<12} {r['agents']:<8} {str(r['success']):<8} {r['collisions']:<12} {r['makespan']:<10} {r['runtime']:<12.3f}")
        
        # Tính trung bình
        avg_runtime = sum(r['runtime'] for r in results) / len(results)
        print(f"\n  📊 Runtime trung bình: {avg_runtime:.3f}s")
        
        # Tìm scenario có runtime lớn nhất
        max_runtime = max(results, key=lambda x: x['runtime'])
        print(f"  🏆 Scenario chậm nhất: {max_runtime['scenario']} ({max_runtime['runtime']:.3f}s)")
    else:
        print("  ❌ Không có kết quả nào!")
    
    return 0


if __name__ == "__main__":
    exit_code = test_runtime_scenarios()
    sys.exit(exit_code)

