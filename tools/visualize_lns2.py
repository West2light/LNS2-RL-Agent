#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script để chạy thuật toán LNS2-RL và hiển thị trực quan các agents di chuyển trên map
"""

import os
import sys
import json
import argparse
import pygame
import time
from typing import List, Tuple

# Thêm thư mục gốc vào path để import các module
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.map_loader import read_map_file, COLORS_PYGAME, _calculate_optimal_cell_size, get_walkable_cells
from lns2.build import my_lns2


def grid_to_obstacle_map(grid):
    """
    Chuyển đổi grid từ map_loader format sang obstacle map format cho LNS2.
    
    Args:
        grid: Grid 2D từ read_map_file (list of list of chars)
        
    Returns:
        list: Obstacle map 2D (list of list of int), 0=walkable, 1=obstacle
    """
    obs_map = []
    for row in grid:
        obs_row = []
        for cell in row:
            # CHỈ '.' là walkable (0), các ký tự khác đều là obstacle (1)
            # '@' = obstacle, 'T' = tree, 'S' = swamp, 'W' = water
            obs_row.append(0 if cell == '.' else 1)
        obs_map.append(obs_row)
    return obs_map


def load_task_instance(task_file):
    """
    Đọc file task instance JSON.
    Hỗ trợ 2 format:
    1. Format từ generate_tasks.py: có map_file, agents, không có paths
    2. Format từ multi_eval.py: có map (folder name), agents, paths, metrics
    
    Args:
        task_file: Đường dẫn đến file JSON task instance
        
    Returns:
        dict: Thông tin task với format chuẩn hóa
    """
    with open(task_file, 'r') as f:
        data = json.load(f)
    
    # Kiểm tra format và chuẩn hóa
    if 'paths' in data:
        # Format từ multi_eval.py - đã có paths
        # Cần tìm map file từ folder name hoặc sử dụng map có sẵn
        result = {
            'map_file': data.get('map_file'),  # Có thể None
            'map_folder': data.get('map'),  # Tên folder
            'width': data['width'],
            'height': data['height'],
            'agents': data['agents'],
            'paths': data['paths'],  # Đã có paths
            'metrics': data.get('metrics', {}),
            'task_num': data.get('task_num'),
            'has_paths': True  # Flag để biết đã có paths
        }
    else:
        # Format từ generate_tasks.py - chưa có paths
        result = {
            'map_file': data['map_file'],
            'width': data['width'],
            'height': data['height'],
            'agents': data['agents'],
            'params': data.get('params', {}),
            'has_paths': False  # Cần chạy LNS2
        }
    
    return result


def run_lns2(grid, agents_data, seed=1234, time_limit=30.0, local_agents=8):
    """
    Chạy thuật toán LNS2 để tìm đường đi cho các agents.
    
    Args:
        grid: Grid 2D của map
        agents_data: List các agents với format [{"id": i, "start": [x,y], "goal": [x,y]}, ...]
        seed: Random seed
        time_limit: Thời gian tối đa để chạy LNS2 (giây)
        local_agents: Số agents local để replan
        
    Returns:
        tuple: (paths, success, num_collisions, makespan, runtime)
            paths: List các path, mỗi path là list of (row, col) = (y, x)
    """
    height = len(grid)
    width = len(grid[0]) if height > 0 else 0
    
    # Chuyển đổi grid sang obstacle map format
    obs_map = grid_to_obstacle_map(grid)
    
    # Chuẩn bị start và goal positions
    # Lưu ý: LNS2 sử dụng (row, col) = (y, x), còn JSON task dùng [x, y]
    start_poss = []
    goal_poss = []
    for agent in sorted(agents_data, key=lambda a: a['id']):
        # Chuyển từ [x, y] sang (row, col) = (y, x)
        start_poss.append((agent['start'][1], agent['start'][0]))
        goal_poss.append((agent['goal'][1], agent['goal'][0]))
    
    num_agents = len(agents_data)
    
    # Tạo LNS2 instance
    lns2_model = my_lns2.MyLns2(
        seed, obs_map, start_poss, goal_poss, 
        num_agents, height, width
    )
    
    # Khởi tạo path planning
    lns2_model.init_pp()
    
    # Nếu không có collision, trả về kết quả ngay
    if lns2_model.num_of_colliding_pairs == 0:
        paths = lns2_model.vector_path
        return paths, True, 0, lns2_model.makespan, lns2_model.runtime
    
    # Chạy LNS2 để giải quyết collisions
    # rest_lns() chỉ trả về bool, không phải tuple
    # rest_lns() tự động gọi extract_path() bên trong (line 571 trong mylns2.cpp)
    success = lns2_model.rest_lns(local_agents, time_limit)
    
    # Đọc các giá trị từ object attributes (không cần gọi extract_path() vì rest_lns đã gọi)
    paths = lns2_model.vector_path
    num_collisions = lns2_model.num_of_colliding_pairs
    makespan = lns2_model.makespan
    runtime = lns2_model.runtime
    
    return paths, success, num_collisions, makespan, runtime


def generate_agent_colors(num_agents):
    """
    Tạo màu sắc khác nhau cho mỗi agent.
    
    Args:
        num_agents: Số lượng agents
        
    Returns:
        list: List các màu RGB
    """
    import colorsys
    colors = []
    for i in range(num_agents):
        hue = i / num_agents
        saturation = 0.7
        value = 0.9
        rgb = colorsys.hsv_to_rgb(hue, saturation, value)
        colors.append(tuple(int(c * 255) for c in rgb))
    return colors


def visualize_paths(grid, paths, agents_data, cell_size=None, max_window_size=(1600, 900), 
                    animation_speed=10, pause_at_end=True):
    """
    Hiển thị animation các agents di chuyển theo paths trên map.
    Đảm bảo agents chỉ di chuyển trong các ô walkable.
    
    Args:
        grid: Grid 2D của map
        paths: List các path từ LNS2, mỗi path là list of (row, col) = (y, x)
        agents_data: List các agents với thông tin start/goal
        cell_size: Kích thước mỗi ô (px), None để tự động
        max_window_size: Kích thước cửa sổ tối đa
        animation_speed: Số frames mỗi timestep (càng lớn càng chậm)
        pause_at_end: Dừng lại ở cuối animation
    """
    height = len(grid)
    width = len(grid[0]) if height > 0 else 0
    
    # Lấy danh sách các ô walkable để validate
    walkable_cells = set(get_walkable_cells(grid))
    print(f"Tổng số ô walkable: {len(walkable_cells)}")
    
    # Validate và filter paths để chỉ giữ lại các vị trí walkable
    validated_paths = []
    invalid_positions_count = 0
    for i, path in enumerate(paths):
        validated_path = []
        for pos in path:
            if len(pos) >= 2:
                # pos là (row, col) = (y, x), chuyển sang (x, y) để check
                row, col = pos[0], pos[1]
                x, y = col, row  # (x, y) từ (row, col) = (y, x)
                
                # Kiểm tra xem (x, y) có trong walkable không
                if (x, y) in walkable_cells:
                    validated_path.append(pos)
                else:
                    invalid_positions_count += 1
                    # Nếu vị trí không walkable, giữ lại vị trí trước đó nếu có
                    if len(validated_path) > 0:
                        validated_path.append(validated_path[-1])
                    # Hoặc bỏ qua vị trí này
            else:
                invalid_positions_count += 1
        
        if len(validated_path) == 0:
            # Nếu toàn bộ path không hợp lệ, tạo path chỉ có start position
            if i < len(agents_data):
                start = agents_data[i]['start']
                # Chuyển [x, y] sang (row, col) = (y, x)
                validated_path = [(start[1], start[0])]
            else:
                validated_path = [(0, 0)]
        
        validated_paths.append(validated_path)
    
    if invalid_positions_count > 0:
        print(f"Warning: Đã phát hiện {invalid_positions_count} vị trí không walkable trong paths. Đã được filter.")
    
    # Sử dụng validated paths
    paths = validated_paths
    
    # Tính cell_size tự động nếu cần
    if cell_size is None:
        cell_size = _calculate_optimal_cell_size(width, height, max_window_size[0], max_window_size[1])
        print(f"Cell size tự động: {cell_size}px")
    
    # Tìm makespan (timestep dài nhất)
    makespan = max(len(path) for path in paths) if paths else 0
    
    # Tạo màu cho mỗi agent
    num_agents = len(paths)
    agent_colors = generate_agent_colors(num_agents)
    
    # Khởi tạo pygame
    pygame.init()
    window_width = width * cell_size
    window_height = height * cell_size
    screen = pygame.display.set_mode((window_width, window_height))
    pygame.display.set_caption(f"LNS2-RL Visualization - {width}x{height} - {num_agents} agents")
    clock = pygame.time.Clock()
    
    # Font để hiển thị thông tin
    font = pygame.font.Font(None, 24)
    small_font = pygame.font.Font(None, 18)
    
    # Vẽ background map một lần - walkable = WHITE, obstacles = GREEN (pixel art style)
    background = pygame.Surface((window_width, window_height))
    background.fill((255, 255, 255))  # Nền trắng (pixel art style)
    for y in range(height):
        for x in range(len(grid[y])):
            cell_type = grid[y][x]
            color = COLORS_PYGAME.get(cell_type, (255, 255, 255))
            # Vẽ ô với padding 1px để tạo grid line mỏng
            rect = pygame.Rect(x * cell_size + 1, y * cell_size + 1, cell_size - 1, cell_size - 1)
            pygame.draw.rect(background, color, rect)
    
    running = True
    timestep = 0
    frame_count = 0
    
    # Lưu vị trí hiện tại của mỗi agent (chỉ ở vị trí walkable)
    agent_positions = []
    for i, path in enumerate(paths):
        if len(path) > 0:
            # path đã là (row, col) = (y, x), cần chuyển sang (x, y) để vẽ
            # path[0] = (row, col) = (y, x), nên (x, y) = (path[0][1], path[0][0])
            x, y = path[0][1], path[0][0]
            # Validate: chỉ dùng nếu walkable
            if (x, y) in walkable_cells:
                agent_positions.append((x, y))
            else:
                # Nếu start không walkable, dùng start từ agents_data
                start = agents_data[i]['start'] if i < len(agents_data) else [0, 0]
                agent_positions.append((start[0], start[1]))
        else:
            # Nếu không có path, dùng start position từ agents_data (đã là [x, y])
            start = agents_data[i]['start'] if i < len(agents_data) else [0, 0]
            agent_positions.append((start[0], start[1]))
    
    # Lưu goal positions (chỉ các goal ở vùng walkable)
    goal_positions = []
    for agent in sorted(agents_data, key=lambda a: a['id']):
        gx, gy = agent['goal'][0], agent['goal'][1]
        # Validate goal position
        if (gx, gy) in walkable_cells:
            goal_positions.append((gx, gy))
        else:
            print(f"Warning: Goal của agent {agent['id']} tại ({gx}, {gy}) không phải walkable!")
            # Vẫn thêm vào để hiển thị, nhưng sẽ không vẽ
            goal_positions.append((gx, gy))
    
    while running and timestep < makespan:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    # Pause/unpause
                    pass
        
        # Vẽ background
        screen.blit(background, (0, 0))
        
        # Vẽ goal positions (vòng tròn nhỏ) - chỉ vẽ nếu ở vùng walkable
        for i, (gx, gy) in enumerate(goal_positions):
            # Chỉ vẽ goal nếu ở vùng walkable
            if (gx, gy) not in walkable_cells:
                continue
                
            if i < len(agent_colors):
                color = agent_colors[i]
                # Goal dùng màu agent với viền dày (pixel art style)
                goal_color = color
                center = (gx * cell_size + cell_size // 2, gy * cell_size + cell_size // 2)
                # Goal circle HOLLOW với viền mảnh (pixel art style)
                goal_radius = max(int(cell_size * 0.8), 7)
                goal_border = max(3, cell_size // 6)  # Viền mảnh cho pixel art
                pygame.draw.circle(screen, goal_color, center, goal_radius, goal_border)
        
        # Cập nhật và vẽ agents
        for i, path in enumerate(paths):
            if timestep < len(path) and len(path) > 0:
                # path đã được convert sang (row, col) = (y, x) ở dòng 431
                # Cần chuyển sang (x, y) để vẽ trên pygame
                row, col = path[timestep]
                # row = y, col = x, nên (x, y) = (col, row)
                x, y = col, row
                
                # Validate lại: chỉ cập nhật nếu vị trí là walkable
                if (x, y) in walkable_cells:
                    agent_positions[i] = (x, y)
                # Nếu không walkable, giữ nguyên vị trí trước đó
            
            # Vẽ agent chỉ nếu ở vị trí walkable
            x, y = agent_positions[i]
            
            # Kiểm tra lại một lần nữa trước khi vẽ
            if (x, y) not in walkable_cells:
                # Nếu không walkable, không vẽ hoặc vẽ màu đỏ cảnh báo
                continue
            
            color = agent_colors[i] if i < len(agent_colors) else (255, 0, 0)
            center = (x * cell_size + cell_size // 2, y * cell_size + cell_size // 2)
            # Pixel art style - size lớn hơn với viền đen mảnh
            radius = max(int(cell_size * 0.9), 8)
            border = max(2, cell_size // 8)  # Viền đen mảnh cho pixel art
            
            # Vẽ vòng tròn agent
            pygame.draw.circle(screen, color, center, radius)
            # Viền đen mảnh để nổi bật (pixel art style)
            pygame.draw.circle(screen, (0, 0, 0), center, radius, border)
            
            # Vẽ số ID agent - luôn hiển thị (không có điều kiện cell_size)
            font_size = max(12, int(cell_size * 0.5))
            id_font = pygame.font.Font(None, font_size)
            text_shadow = id_font.render(str(i), True, (0, 0, 0))
            text = id_font.render(str(i), True, (255, 255, 255))
            text_rect = text.get_rect(center=center)
            # Vẽ shadow
            screen.blit(text_shadow, (text_rect.x + 1, text_rect.y + 1))
            # Vẽ text chính
            screen.blit(text, text_rect)
        
        # Hiển thị thông tin
        info_text = [
            f"Timestep: {timestep}/{makespan-1}",
            f"Agents: {num_agents}",
            "Press ESC to exit"
        ]
        y_offset = 10
        for text_line in info_text:
            text_surface = font.render(text_line, True, (0, 0, 0))
            # Vẽ nền trắng cho text
            text_bg = pygame.Surface((text_surface.get_width() + 4, text_surface.get_height() + 4))
            text_bg.fill((255, 255, 255))
            text_bg.set_alpha(200)
            screen.blit(text_bg, (5, y_offset - 2))
            screen.blit(text_surface, (7, y_offset))
            y_offset += 25
        
        pygame.display.flip()
        
        # Điều khiển tốc độ animation
        frame_count += 1
        if frame_count >= animation_speed:
            timestep += 1
            frame_count = 0
        
        clock.tick(30)
    
    # Dừng ở cuối nếu cần
    if pause_at_end and running:
        print("Animation hoàn thành. Nhấn ESC để thoát.")
        paused = True
        while paused and running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    paused = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                        paused = False
    
    pygame.quit()


def find_map_file_from_folder(folder_name, project_root):
    """
    Tìm file .map từ tên folder.
    Tìm trong thư mục Map/ với pattern *{folder_name}*.map hoặc tìm file .map đầu tiên.
    
    Args:
        folder_name: Tên folder (ví dụ: 'maps_60_10_10_0.175')
        project_root: Đường dẫn thư mục gốc project
        
    Returns:
        str hoặc None: Đường dẫn đến file .map nếu tìm thấy
    """
    map_dir = os.path.join(project_root, "Map")
    if not os.path.exists(map_dir):
        return None
    
    # Tìm tất cả file .map
    map_files = [f for f in os.listdir(map_dir) if f.endswith('.map')]
    
    if not map_files:
        return None
    
    # Nếu chỉ có 1 file, dùng file đó
    if len(map_files) == 1:
        return os.path.join(map_dir, map_files[0])
    
    # Nếu có nhiều file, thử tìm file phù hợp nhất
    # (Có thể cải thiện logic này sau)
    return os.path.join(map_dir, map_files[0])


def main():
    parser = argparse.ArgumentParser(
        description="Chạy LNS2-RL và hiển thị visualization trên map"
    )
    parser.add_argument("--task", required=True, 
                       help="Đường dẫn đến file JSON task instance (từ generate_tasks.py hoặc multi_eval.py)")
    parser.add_argument("--output", action="store_true",
                       help="File là output từ multi_eval.py (đã có paths, không cần chạy LNS2)")
    parser.add_argument("--seed", type=int, default=1234, 
                       help="Random seed cho LNS2 (chỉ dùng khi chưa có paths)")
    parser.add_argument("--time_limit", type=float, default=30.0,
                       help="Thời gian tối đa chạy LNS2 (giây, chỉ dùng khi chưa có paths)")
    parser.add_argument("--local_agents", type=int, default=8,
                       help="Số agents local để replan (chỉ dùng khi chưa có paths)")
    parser.add_argument("--cell_size", type=int, default=None,
                       help="Kích thước mỗi ô (px), None để tự động")
    parser.add_argument("--animation_speed", type=int, default=10,
                       help="Số frames mỗi timestep (càng lớn càng chậm)")
    parser.add_argument("--no_pause", action="store_true",
                       help="Không dừng ở cuối animation")
    
    args = parser.parse_args()
    
    # Đọc task instance
    print("=" * 60)
    print("ĐANG ĐỌC TASK INSTANCE...")
    print("=" * 60)
    task = load_task_instance(args.task)
    
    # Xác định map file
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    map_path = None
    
    if task.get('has_paths'):
        # Format từ multi_eval.py
        print("Phát hiện format từ multi_eval.py (đã có paths)")
        if task.get('map_file'):
            map_path = task['map_file']
            # Nếu là đường dẫn tương đối, đảm bảo tìm trong thư mục Map/
            if not os.path.isabs(map_path):
                # Nếu không bắt đầu với Map/, thêm Map/ vào
                if not map_path.startswith('Map/') and not map_path.startswith('Map\\'):
                    map_path = os.path.join('Map', os.path.basename(map_path))
                map_path = os.path.join(project_root, map_path)
        elif task.get('map_folder'):
            # Tìm map file từ folder name
            map_path = find_map_file_from_folder(task['map_folder'], project_root)
            if map_path:
                print(f"Tìm thấy map file: {map_path}")
            else:
                print(f"Warning: Không tìm thấy map file từ folder '{task['map_folder']}'")
                print("Sẽ thử tìm file .map đầu tiên trong thư mục Map/")
                map_dir = os.path.join(project_root, "Map")
                if os.path.exists(map_dir):
                    map_files = [f for f in os.listdir(map_dir) if f.endswith('.map')]
                    if map_files:
                        map_path = os.path.join(map_dir, map_files[0])
                        print(f"Sử dụng: {map_path}")
        
        if not map_path:
            print("Lỗi: Không thể xác định map file. Vui lòng chỉ định --map_file")
            return
        
        print(f"Map file: {map_path}")
        print(f"Kích thước: {task['width']} x {task['height']}")
        print(f"Số agents: {len(task['agents'])}")
        if task.get('metrics'):
            metrics = task['metrics']
            print(f"Metrics: success={metrics.get('success', 0)}, makespan={metrics.get('makespan', 0)}, "
                  f"sum_of_cost={metrics.get('sum_of_cost', 0)}")
        
        # Đọc map
        if not os.path.exists(map_path):
            print(f"Lỗi: Không tìm thấy file map: {map_path}")
            return
        
        print(f"\nĐang đọc map từ: {map_path}")
        grid = read_map_file(map_path)
        
        # Chuyển đổi paths từ format [x, y] sang (row, col) = (y, x) cho visualization
        # Lưu ý: paths từ multi_eval.py đã là [x, y], cần convert sang (y, x) = (row, col)
        paths = []
        for path in task['paths']:
            if path and len(path) > 0:
                # path là list các [x, y], chuyển sang (row, col) = (y, x)
                paths.append([(pos[1], pos[0]) for pos in path])
            else:
                paths.append([])
        
        print("\n" + "=" * 60)
        print("ĐANG HIỂN THỊ VISUALIZATION (từ paths đã có)...")
        print("(Nhấn ESC để thoát)")
        print("=" * 60)
        
        visualize_paths(
            grid, paths, task['agents'],
            cell_size=args.cell_size,
            animation_speed=args.animation_speed,
            pause_at_end=not args.no_pause
        )
        
    else:
        # Format từ generate_tasks.py - cần chạy LNS2
        print("Phát hiện format từ generate_tasks.py (cần chạy LNS2)")
        map_path = task['map_file']
        # Nếu là đường dẫn tương đối, đảm bảo tìm trong thư mục Map/
        if not os.path.isabs(map_path):
            # Nếu không bắt đầu với Map/, thêm Map/ vào
            if not map_path.startswith('Map/') and not map_path.startswith('Map\\'):
                map_path = os.path.join('Map', os.path.basename(map_path))
            map_path = os.path.join(project_root, map_path)
        
        print(f"Map file: {map_path}")
        print(f"Kích thước: {task['width']} x {task['height']}")
        print(f"Số agents: {len(task['agents'])}")
        
        if not os.path.exists(map_path):
            print(f"Lỗi: Không tìm thấy file map: {map_path}")
            return
        
        print(f"\nĐang đọc map từ: {map_path}")
        grid = read_map_file(map_path)
        
        # Chạy LNS2
        print("\n" + "=" * 60)
        print("ĐANG CHẠY THUẬT TOÁN LNS2...")
        print("=" * 60)
        start_time = time.time()
        
        paths, success, num_collisions, makespan, runtime = run_lns2(
            grid, task['agents'], 
            seed=args.seed,
            time_limit=args.time_limit,
            local_agents=args.local_agents
        )
        
        elapsed = time.time() - start_time
        
        print(f"\nKết quả:")
        print(f"  - Thành công: {success}")
        print(f"  - Số collisions: {num_collisions}")
        print(f"  - Makespan: {makespan}")
        print(f"  - Runtime LNS2: {runtime:.3f}s")
        print(f"  - Tổng thời gian: {elapsed:.3f}s")
        
        if not success:
            print("\nCảnh báo: LNS2 chưa giải quyết hết collisions!")
        
        # Hiển thị visualization
        print("\n" + "=" * 60)
        print("ĐANG HIỂN THỊ VISUALIZATION...")
        print("(Nhấn ESC để thoát)")
        print("=" * 60)
        
        visualize_paths(
            grid, paths, task['agents'],
            cell_size=args.cell_size,
            animation_speed=args.animation_speed,
            pause_at_end=not args.no_pause
        )
    
    print("\nHoàn thành!")


if __name__ == "__main__":
    main()

