# -*- coding: utf-8 -*-
"""
Module interactive để đọc map, sinh agents từ walkable cells, và chạy LNS2-RL
"""

import pygame
import random
import sys
import os
import json
from map_loader import read_map_file, get_walkable_cells, COLORS_PYGAME, _calculate_optimal_cell_size

# Thêm thư mục gốc vào path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from lns2.build import my_lns2
    LNS2_AVAILABLE = True
except ImportError:
    print("Warning: LNS2 module không khả dụng. Chỉ có thể hiển thị map và agents.")
    LNS2_AVAILABLE = False


def generate_agents_from_walkable(walkable_cells, n_agents, min_dist=5, seed=None):
    """
    Sinh agents từ các ô walkable.
    
    Args:
        walkable_cells: List các tuple (x, y) của các ô có thể đi
        n_agents: Số lượng agents
        min_dist: Khoảng cách tối thiểu giữa start và goal (manhattan)
        seed: Random seed
        
    Returns:
        list: List các agents với format [{"id": i, "start": [x, y], "goal": [x, y]}, ...]
    """
    if seed is not None:
        random.seed(seed)
    
    if len(walkable_cells) < 2 * n_agents:
        raise ValueError(f"Không đủ ô walkable ({len(walkable_cells)}) để sinh {n_agents} agents. Cần ít nhất {2 * n_agents} ô.")
    
    agents = []
    used_positions = set()
    tries = 0
    max_tries = n_agents * 200
    
    for aid in range(n_agents):
        ok = False
        while not ok and tries < max_tries:
            tries += 1
            start = random.choice(walkable_cells)
            goal = random.choice(walkable_cells)
            
            if start == goal:
                continue
            if start in used_positions or goal in used_positions:
                continue
            
            # Tính khoảng cách manhattan
            dist = abs(start[0] - goal[0]) + abs(start[1] - goal[1])
            if dist < min_dist:
                continue
            
            # Accept
            used_positions.add(start)
            used_positions.add(goal)
            agents.append({
                "id": aid,
                "start": [start[0], start[1]],
                "goal": [goal[0], goal[1]]
            })
            ok = True
        
        if not ok:
            raise RuntimeError(f"Không thể sinh agent {aid}. Thử giảm n_agents hoặc min_dist.")
    
    return agents


def grid_to_obstacle_map(grid):
    """Chuyển grid sang obstacle map format cho LNS2"""
    obs_map = []
    for row in grid:
        obs_row = []
        for cell in row:
            # CHỈ '.' là walkable (0), các ký tự khác là obstacle (1)
            # '@' = obstacle, 'T' = tree, 'S' = swamp, 'W' = water
            obs_row.append(0 if cell == '.' else 1)
        obs_map.append(obs_row)
    return obs_map


def run_lns2_on_map(grid, agents_data, seed=1234, time_limit=30.0, local_agents=8):
    """
    Chạy LNS2 trên map với agents đã cho.
    
    Returns:
        tuple: (paths, success, num_collisions, makespan, runtime)
    """
    if not LNS2_AVAILABLE:
        raise RuntimeError("LNS2 module không khả dụng")
    
    height = len(grid)
    width = len(grid[0]) if height > 0 else 0
    
    obs_map = grid_to_obstacle_map(grid)
    
    # Chuẩn bị start và goal positions cho LNS2 (format: (row, col) = (y, x))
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
    
    if lns2_model.num_of_colliding_pairs == 0:
        paths = lns2_model.vector_path
        return paths, True, 0, lns2_model.makespan, lns2_model.runtime
    
    # Chạy LNS2 để giải quyết collisions
    success, num_collisions, iter_times, makespan, runtime, paths = \
        lns2_model.rest_lns(local_agents, time_limit)
    
    return paths, success, num_collisions, makespan, runtime


def generate_agent_colors(num_agents, color_choice='auto'):
    """
    Tạo màu sắc cho agents.
    
    Args:
        num_agents: Số lượng agents
        color_choice: 'auto' (tự động), 'red', 'blue', 'green', 'yellow', 'cyan', 'magenta'
        
    Returns:
        list: List các màu RGB
    """
    import colorsys
    
    if color_choice == 'auto':
        colors = []
        for i in range(num_agents):
            hue = i / num_agents
            saturation = 0.7
            value = 0.9
            rgb = colorsys.hsv_to_rgb(hue, saturation, value)
            colors.append(tuple(int(c * 255) for c in rgb))
        return colors
    else:
        color_map = {
            'red': (255, 0, 0),
            'blue': (0, 0, 255),
            'green': (0, 255, 0),
            'yellow': (255, 255, 0),
            'cyan': (0, 255, 255),
            'magenta': (255, 0, 255),
        }
        base_color = color_map.get(color_choice, (255, 0, 0))
        # Tạo các biến thể của màu
        colors = []
        for i in range(num_agents):
            factor = 0.7 + 0.3 * (i / max(num_agents, 1))
            colors.append(tuple(int(c * factor) for c in base_color))
        return colors


def draw_map_with_agents(grid, agents_data, paths=None, agent_colors=None, 
                         cell_size=None, max_window_size=(1600, 900),
                         animation_speed=10, run_lns2=True):
    """
    Hiển thị map với agents và chạy LNS2 nếu cần.
    
    Args:
        grid: Grid 2D của map
        agents_data: List các agents
        paths: Paths đã có (nếu None và run_lns2=True thì sẽ chạy LNS2)
        agent_colors: List màu cho agents (nếu None thì tự động)
        cell_size: Kích thước ô
        max_window_size: Kích thước cửa sổ tối đa
        animation_speed: Tốc độ animation
        run_lns2: Có chạy LNS2 không
    """
    height = len(grid)
    width = len(grid[0]) if height > 0 else 0
    
    if cell_size is None:
        cell_size = _calculate_optimal_cell_size(width, height, max_window_size[0], max_window_size[1])
        print(f"Cell size tự động: {cell_size}px")
    
    # Tạo màu cho agents
    num_agents = len(agents_data)
    if agent_colors is None:
        agent_colors = generate_agent_colors(num_agents)
    
    # Chạy LNS2 nếu cần
    if paths is None and run_lns2 and LNS2_AVAILABLE:
        print("\n" + "=" * 60)
        print("ĐANG CHẠY THUẬT TOÁN LNS2...")
        print("=" * 60)
        try:
            paths, success, num_collisions, makespan, runtime = run_lns2_on_map(grid, agents_data)
            print(f"Kết quả: success={success}, collisions={num_collisions}, makespan={makespan}, runtime={runtime:.3f}s")
            if not success:
                print("Cảnh báo: LNS2 chưa giải quyết hết collisions!")
        except Exception as e:
            print(f"Lỗi khi chạy LNS2: {e}")
            paths = []
            makespan = 0
    
    # Tính makespan
    if paths:
        makespan = max(len(path) for path in paths) if paths else 0
    else:
        makespan = 0
    
    # Khởi tạo pygame
    pygame.init()
    window_width = width * cell_size
    window_height = height * cell_size
    screen = pygame.display.set_mode((window_width, window_height))
    pygame.display.set_caption(f"Map with Agents - {width}x{height} - {num_agents} agents")
    clock = pygame.time.Clock()
    
    # Font
    font = pygame.font.Font(None, 24)
    small_font = pygame.font.Font(None, 18)
    
    # Vẽ background map
    background = pygame.Surface((window_width, window_height))
    for y in range(height):
        for x in range(len(grid[y])):
            cell_type = grid[y][x]
            color = COLORS_PYGAME.get(cell_type, (255, 255, 255))
            rect = pygame.Rect(x * cell_size, y * cell_size, cell_size, cell_size)
            pygame.draw.rect(background, color, rect)
    
    # Khởi tạo agent positions
    agent_positions = []
    for i, agent in enumerate(agents_data):
        agent_positions.append((agent['start'][0], agent['start'][1]))
    
    running = True
    timestep = 0
    frame_count = 0
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
        
        # Vẽ background
        screen.blit(background, (0, 0))
        
        # Vẽ goal positions
        for i, agent in enumerate(agents_data):
            if i < len(agent_colors):
                color = agent_colors[i]
                goal_color = tuple(min(255, c + 50) for c in color)
                gx, gy = agent['goal']
                center = (gx * cell_size + cell_size // 2, gy * cell_size + cell_size // 2)
                # Goal circle TO HẠT ĐẬU, viền dày
                goal_radius = max(int(cell_size * 0.8), 6)
                goal_border = max(3, cell_size // 5)
                pygame.draw.circle(screen, goal_color, center, goal_radius, goal_border)
        
        # Cập nhật và vẽ agents
        if paths and timestep < makespan:
            for i, path in enumerate(paths):
                if timestep < len(path) and len(path) > 0:
                    # path là (row, col) = (y, x), chuyển sang (x, y)
                    row, col = path[timestep]
                    agent_positions[i] = (col, row)
        
        # Vẽ agents
        for i, (x, y) in enumerate(agent_positions):
            if i < len(agent_colors):
                color = agent_colors[i]
            else:
                color = (255, 0, 0)
            
            center = (x * cell_size + cell_size // 2, y * cell_size + cell_size // 2)
            # TĂNG SIZE CỰC LỚN - gần bằng cả ô để dễ nhìn
            radius = max(int(cell_size * 0.9), 8)
            border = max(3, cell_size // 4)
            
            pygame.draw.circle(screen, color, center, radius)
            # Viền đen DÀY để nổi bật
            pygame.draw.circle(screen, (0, 0, 0), center, radius, border)
            
            if cell_size >= 10:
                text = small_font.render(str(i), True, (255, 255, 255))
                text_rect = text.get_rect(center=center)
                screen.blit(text, text_rect)
        
        # Hiển thị thông tin
        info_text = [
            f"Timestep: {timestep}/{makespan-1 if makespan > 0 else 0}",
            f"Agents: {num_agents}",
            "Press ESC to exit"
        ]
        y_offset = 10
        for text_line in info_text:
            text_surface = font.render(text_line, True, (0, 0, 0))
            text_bg = pygame.Surface((text_surface.get_width() + 4, text_surface.get_height() + 4))
            text_bg.fill((255, 255, 255))
            text_bg.set_alpha(200)
            screen.blit(text_bg, (5, y_offset - 2))
            screen.blit(text_surface, (7, y_offset))
            y_offset += 25
        
        pygame.display.flip()
        
        # Điều khiển animation
        if paths and makespan > 0:
            frame_count += 1
            if frame_count >= animation_speed:
                timestep += 1
                frame_count = 0
                if timestep >= makespan:
                    timestep = makespan - 1  # Dừng ở timestep cuối
        
        clock.tick(30)
    
    pygame.quit()


def main():
    """Hàm chính với interactive input"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Đọc map, sinh agents và chạy LNS2-RL")
    parser.add_argument("--map", required=True, help="Đường dẫn đến file .map trong thư mục Map/")
    parser.add_argument("--agents", type=int, default=10, help="Số lượng agents")
    parser.add_argument("--color", default="auto", 
                       choices=['auto', 'red', 'blue', 'green', 'yellow', 'cyan', 'magenta'],
                       help="Màu sắc cho agents")
    parser.add_argument("--min_dist", type=int, default=5, 
                       help="Khoảng cách tối thiểu giữa start và goal")
    parser.add_argument("--seed", type=int, default=None, help="Random seed")
    parser.add_argument("--no_lns2", action="store_true", 
                       help="Không chạy LNS2, chỉ hiển thị agents")
    parser.add_argument("--time_limit", type=float, default=30.0,
                       help="Thời gian tối đa chạy LNS2 (giây)")
    parser.add_argument("--animation_speed", type=int, default=10,
                       help="Tốc độ animation")
    
    args = parser.parse_args()
    
    # Đọc map
    map_path = args.map
    if not os.path.isabs(map_path):
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        map_path = os.path.join(project_root, "Map", map_path)
    
    if not os.path.exists(map_path):
        print(f"Lỗi: Không tìm thấy file map: {map_path}")
        return
    
    print("=" * 60)
    print("ĐANG ĐỌC MAP...")
    print("=" * 60)
    grid = read_map_file(map_path)
    
    height = len(grid)
    width = len(grid[0]) if height > 0 else 0
    print(f"Kích thước map: {width} x {height}")
    
    # Lấy các ô walkable
    walkable = get_walkable_cells(grid)
    print(f"Số ô walkable: {len(walkable)}")
    
    # Sinh agents
    print("\n" + "=" * 60)
    print(f"ĐANG SINH {args.agents} AGENTS TỪ WALKABLE CELLS...")
    print("=" * 60)
    try:
        agents = generate_agents_from_walkable(
            walkable, args.agents, 
            min_dist=args.min_dist, 
            seed=args.seed
        )
        print(f"Đã sinh {len(agents)} agents thành công!")
    except Exception as e:
        print(f"Lỗi: {e}")
        return
    
    # Hiển thị và chạy LNS2
    print("\n" + "=" * 60)
    print("ĐANG HIỂN THỊ MAP VỚI AGENTS...")
    print("(Nhấn ESC để thoát)")
    print("=" * 60)
    
    agent_colors = generate_agent_colors(len(agents), args.color)
    
    draw_map_with_agents(
        grid, agents,
        paths=None,
        agent_colors=agent_colors,
        animation_speed=args.animation_speed,
        run_lns2=not args.no_lns2
    )
    
    print("\nHoàn thành!")


if __name__ == "__main__":
    main()

