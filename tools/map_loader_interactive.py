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
    Chạy thuật toán LNS2 để tìm đường đi cho các agents.
    
    Returns:
        tuple: (paths, success, num_collisions, makespan, runtime)
    """
    if not LNS2_AVAILABLE:
        print("❌ Lỗi: LNS2 module không khả dụng!")
        return [], False, -1, 0, 0.0
    
    height = len(grid)
    width = len(grid[0]) if height > 0 else 0
    
    # Chuyển đổi grid sang obstacle map
    obs_map = grid_to_obstacle_map(grid)
    
    # Chuẩn bị start và goal positions (y, x)
    start_poss = [(agent['start'][1], agent['start'][0]) for agent in agents_data]
    goal_poss = [(agent['goal'][1], agent['goal'][0]) for agent in agents_data]
    
    print(f"\n  📊 Thông tin LNS2:")
    print(f"    - Số agents: {len(agents_data)}")
    print(f"    - Map size: {width}x{height}")
    print(f"    - Time limit: {time_limit}s")
    print(f"    - Local agents: {local_agents}")
    print(f"    - Seed: {seed}")
    
    try:
        # Khởi tạo LNS2 (phải dùng positional arguments, không dùng kwargs)
        lns2 = my_lns2.MyLns2(
            seed,              # arg0: int
            obs_map,           # arg1: list[list[int]]
            start_poss,        # arg2: list[tuple[int, int]]
            goal_poss,         # arg3: list[tuple[int, int]]
            len(agents_data),  # arg4: int (num_agents)
            height,            # arg5: int (height)
            width              # arg6: int (width)
        )
        
        # ✅ QUAN TRỌNG: Khởi tạo preprocessing
        print(f"  ⏳ Đang khởi tạo preprocessing...")
        import time
        init_start = time.time()
        lns2.init_pp()
        init_time = time.time() - init_start
        
        # Kiểm tra collisions sau init_pp
        collisions_after_init = lns2.num_of_colliding_pairs
        print(f"  ✓ Preprocessing hoàn thành ({init_time:.3f}s)")
        print(f"    - Collisions sau init_pp: {collisions_after_init}")
        
        # ✅ Chạy thuật toán LNS2 (chỉ nếu có collision)
        if collisions_after_init == 0:
            print(f"  ℹ️  Không có collision sau preprocessing, bỏ qua rest_lns()")
            print(f"    → Thuật toán đã hoàn thành ở bước preprocessing!")
            success = True
            actual_runtime = init_time
        else:
            print(f"  ⏳ Đang chạy LNS2 optimization (max {time_limit}s)...")
            start_time = time.time()
            # rest_lns nhận positional args: (num_local_ag, cutoffTime) -> returns bool
            # rest_lns tự động gọi extract_path() bên trong (line 571 trong mylns2.cpp)
            success = lns2.rest_lns(local_agents, time_limit)
            actual_runtime = time.time() - start_time

        # Đọc các trường từ đối tượng C++ (không cần gọi extract_path() vì rest_lns đã gọi)
        paths = lns2.vector_path
        num_collisions = lns2.num_of_colliding_pairs
        makespan = lns2.makespan
        runtime = lns2.runtime
        iter_times = lns2.iter_times
        
        # ✅ Kiểm tra kết quả
        if not paths:
            print(f"  ❌ LNS2 không trả về paths!")
            return [], False, -1, 0, 0.0
        
        if all(len(path) == 0 for path in paths):
            print(f"  ❌ Tất cả paths đều rỗng!")
            return paths, False, -1, 0, 0.0
        
        # Debug output
        print(f"\n  ✅ LNS2 hoàn thành:")
        print(f"    - Success: {success}")
        print(f"    - Collisions: {num_collisions}")
        print(f"    - Makespan: {makespan}")
        print(f"    - Iterations: {iter_times}")
        if collisions_after_init == 0:
            print(f"    - Preprocessing time: {init_time:.3f}s")
            print(f"    - Optimization time: 0.000s (không cần chạy)")
            print(f"    - Total runtime: {init_time:.3f}s")
        else:
            print(f"    - Preprocessing time: {init_time:.3f}s")
            print(f"    - Optimization time (C++): {runtime:.3f}s")
            print(f"    - Optimization time (Python): {actual_runtime:.3f}s")
            print(f"    - Total runtime: {init_time + actual_runtime:.3f}s")
        print(f"    - Số paths: {len(paths)}")
        print(f"    - Path lengths: min={min(len(p) for p in paths)}, max={max(len(p) for p in paths)}, avg={sum(len(p) for p in paths)/len(paths):.1f}")
        
        # ✅ Cảnh báo nếu kết quả bất thường
        if makespan == 0:
            print(f"  ⚠️ WARNING: makespan=0 là bất thường!")
        
        # Giải thích về runtime
        if collisions_after_init == 0:
            print(f"  ℹ️  Giải thích: Preprocessing đã tìm được solution không có collision,")
            print(f"     nên phần optimization (rest_lns) không cần chạy.")
        elif runtime < 0.001 and num_collisions > 0:
            print(f"  ⚠️ WARNING: Optimization runtime quá nhỏ ({runtime:.6f}s) nhưng vẫn có {num_collisions} collisions!")
        
        # Sử dụng total runtime (preprocessing + optimization)
        if collisions_after_init == 0:
            # Chỉ có preprocessing
            final_runtime = init_time
        else:
            # Preprocessing + optimization
            # Sử dụng runtime từ C++ nếu có, nếu không dùng Python measured
            if runtime > 0.001:
                final_runtime = init_time + runtime
            else:
                final_runtime = init_time + actual_runtime
        
        return paths, success, num_collisions, makespan, final_runtime
        
    except Exception as e:
        print(f"  ❌ Lỗi khi chạy LNS2: {e}")
        import traceback
        traceback.print_exc()
        return [], False, -1, 0, 0.0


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
    
    # Vẽ background map - walkable = WHITE, obstacles = GREEN (pixel art style)
    background = pygame.Surface((window_width, window_height))
    background.fill((255, 255, 255))  # Nền trắng (pixel art style)
    for y in range(height):
        for x in range(len(grid[y])):
            cell_type = grid[y][x]
            color = COLORS_PYGAME.get(cell_type, (255, 255, 255))
            # Vẽ ô với padding 1px để tạo grid line mỏng
            rect = pygame.Rect(x * cell_size + 1, y * cell_size + 1, cell_size - 1, cell_size - 1)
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
                goal_color = color
                gx, gy = agent['goal']
                center = (gx * cell_size + cell_size // 2, gy * cell_size + cell_size // 2)
                goal_radius = max(int(cell_size * 0.8), 7)
                goal_border = max(3, cell_size // 6)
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
            # Pixel art style - size lớn hơn với viền đen mảnh
            radius = max(int(cell_size * 0.9), 8)
            border = max(2, cell_size // 8)
            
            pygame.draw.circle(screen, color, center, radius)
            pygame.draw.circle(screen, (0, 0, 0), center, radius, border)
            
            # Luôn hiển thị ID (không có điều kiện cell_size)
            font_size = max(12, int(cell_size * 0.5))
            id_font = pygame.font.Font(None, font_size)
            text_shadow = id_font.render(str(i), True, (0, 0, 0))
            text = id_font.render(str(i), True, (255, 255, 255))
            text_rect = text.get_rect(center=center)
            screen.blit(text_shadow, (text_rect.x + 1, text_rect.y + 1))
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

