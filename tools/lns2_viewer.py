#!/usr/bin/env python3
"""
LNS2 Integrated Map Viewer
Combines enhanced_map_viewer.py and visualize_lns2.py functionality
"""

import pygame
import sys
import os
import argparse
import random
import colorsys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.map_loader import read_map_file, get_walkable_cells

# Try to import VideoRecorder
try:
    from tools.video_record import VideoRecorder
    VIDEO_AVAILABLE = True
except ImportError:
    VIDEO_AVAILABLE = False
    print("Warning: VideoRecorder not available. Install: pip install opencv-python")

# Try to import LNS2
try:
    from lns2.build import my_lns2
    LNS2_AVAILABLE = True
except ImportError:
    LNS2_AVAILABLE = False
    print("Warning: LNS2 module not available. Run without pathfinding.")

# ============================================================================
# CONFIGURATION
# ============================================================================

class Config:
    WINDOW_WIDTH = 1366
    WINDOW_HEIGHT = 768
    INFO_PANEL_WIDTH = 320
    MAP_AREA_PADDING = 15
    
    MIN_ZOOM = 0.1
    MAX_ZOOM = 10.0
    ZOOM_STEP = 0.15
    
    # Colors
    BG_COLOR = (25, 25, 35)
    PANEL_BG = (35, 35, 50)
    PANEL_BORDER = (60, 60, 80)
    TEXT_COLOR = (220, 220, 230)
    TEXT_SECONDARY = (150, 150, 170)
    ACCENT_COLOR = (100, 150, 255)
    SUCCESS_COLOR = (80, 200, 120)
    WARNING_COLOR = (255, 180, 80)
    ERROR_COLOR = (255, 100, 100)
    
    CELL_COLORS = {
        '.': (60, 180, 120),
        '@': (45, 45, 60),
        'T': (80, 60, 40),
        'S': (60, 100, 80),
        'W': (50, 80, 140),
    }
    
    GRID_LINE_COLOR = (40, 40, 55)
    SHOW_GRID_THRESHOLD = 4

# ============================================================================
# LNS2 FUNCTIONS (from visualize_lns2.py)
# ============================================================================

def grid_to_obstacle_map(grid):
    """Convert grid to LNS2 format (0=walkable, 1=obstacle)"""
    return [[0 if cell == '.' else 1 for cell in row] for row in grid]

def generate_agent_colors(num_agents):
    """Generate distinct colors for agents"""
    colors = []
    for i in range(num_agents):
        hue = i / max(num_agents, 1)
        rgb = colorsys.hsv_to_rgb(hue, 0.7, 0.9)
        colors.append(tuple(int(c * 255) for c in rgb))
    return colors

def generate_random_agents(walkable_cells, num_agents, min_distance=10):
    """Generate random agents with start and goal positions"""
    if len(walkable_cells) < num_agents * 2:
        num_agents = len(walkable_cells) // 2
    
    agents = []
    used_starts = set()
    used_goals = set()
    
    walkable_list = list(walkable_cells)
    random.shuffle(walkable_list)
    
    for i in range(num_agents):
        # Find valid start
        start = None
        for pos in walkable_list:
            if pos not in used_starts and pos not in used_goals:
                valid = True
                for used in used_starts:
                    if abs(pos[0] - used[0]) + abs(pos[1] - used[1]) < min_distance:
                        valid = False
                        break
                if valid:
                    start = pos
                    break
        
        if start is None:
            for pos in walkable_list:
                if pos not in used_starts and pos not in used_goals:
                    start = pos
                    break
        
        if start is None:
            break
        
        used_starts.add(start)
        
        # Find valid goal
        goal = None
        for pos in reversed(walkable_list):
            if pos not in used_starts and pos not in used_goals:
                dist = abs(pos[0] - start[0]) + abs(pos[1] - start[1])
                if dist >= min_distance:
                    goal = pos
                    break
        
        if goal is None:
            for pos in reversed(walkable_list):
                if pos not in used_starts and pos not in used_goals:
                    goal = pos
                    break
        
        if goal is None:
            break
        
        used_goals.add(goal)
        agents.append({
            'id': i,
            'start': list(start),
            'goal': list(goal)
        })
    
    return agents

def run_lns2(grid, agents_data, seed=1234, time_limit=30.0, local_agents=8):
    """Run LNS2 algorithm"""
    if not LNS2_AVAILABLE:
        return None, False, 0, 0, 0
    
    height = len(grid)
    width = len(grid[0]) if height > 0 else 0
    
    obs_map = grid_to_obstacle_map(grid)
    
    start_poss = []
    goal_poss = []
    for agent in sorted(agents_data, key=lambda a: a['id']):
        start_poss.append((agent['start'][1], agent['start'][0]))
        goal_poss.append((agent['goal'][1], agent['goal'][0]))
    
    num_agents = len(agents_data)
    
    lns2_model = my_lns2.MyLns2(
        seed, obs_map, start_poss, goal_poss, 
        num_agents, height, width
    )
    
    lns2_model.init_pp()
    
    if lns2_model.num_of_colliding_pairs == 0:
        paths = lns2_model.vector_path
        return paths, True, 0, lns2_model.makespan, lns2_model.runtime
    
    success = lns2_model.rest_lns(local_agents, time_limit)
    
    paths = lns2_model.vector_path
    num_collisions = lns2_model.num_of_colliding_pairs
    makespan = lns2_model.makespan
    runtime = lns2_model.runtime
    
    return paths, success, num_collisions, makespan, runtime

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_map_info(grid):
    height = len(grid)
    width = len(grid[0]) if height > 0 else 0
    
    cell_counts = {}
    for row in grid:
        for cell in row:
            cell_counts[cell] = cell_counts.get(cell, 0) + 1
    
    walkable_count = cell_counts.get('.', 0)
    total_cells = width * height
    
    return {
        'width': width,
        'height': height,
        'total_cells': total_cells,
        'walkable_count': walkable_count,
        'walkable_percent': (walkable_count / total_cells * 100) if total_cells > 0 else 0,
        'cell_counts': cell_counts,
    }

# ============================================================================
# UI COMPONENTS
# ============================================================================

class Button:
    def __init__(self, x, y, width, height, text, color=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color or Config.ACCENT_COLOR
        self.hover_color = tuple(min(c + 30, 255) for c in self.color)
        self.is_hovered = False
        self.enabled = True
        self.font = pygame.font.SysFont('segoeui', 13, bold=True)
    
    def handle_event(self, event):
        if not self.enabled:
            return False
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False
    
    def draw(self, surface):
        if self.enabled:
            color = self.hover_color if self.is_hovered else self.color
        else:
            color = (80, 80, 80)
        
        pygame.draw.rect(surface, color, self.rect, border_radius=5)
        text_surf = self.font.render(self.text, True, (255, 255, 255))
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

class InputBox:
    def __init__(self, x, y, width, height, default_value=""):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = str(default_value)
        self.active = False
        self.font = pygame.font.SysFont('segoeui', 14)
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        elif event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.unicode.isdigit():
                self.text += event.unicode
    
    def draw(self, surface):
        color = Config.ACCENT_COLOR if self.active else Config.PANEL_BORDER
        pygame.draw.rect(surface, Config.PANEL_BG, self.rect)
        pygame.draw.rect(surface, color, self.rect, 2, border_radius=3)
        text_surf = self.font.render(self.text, True, Config.TEXT_COLOR)
        surface.blit(text_surf, (self.rect.x + 8, self.rect.y + 5))
    
    def get_value(self, default=0):
        try:
            return int(self.text)
        except:
            return default

class InfoPanel:
    def __init__(self, x, width, height):
        self.rect = pygame.Rect(x, 0, width, height)
        self.font_title = pygame.font.SysFont('segoeui', 14, bold=True)
        self.font_normal = pygame.font.SysFont('segoeui', 12)
        self.font_small = pygame.font.SysFont('segoeui', 10)
        
        bx = x + 12
        bw = width - 24  # button width that fits panel
        bw2 = (bw - 10) // 2  # half width for side-by-side buttons
        
        # Map controls  (y=195)
        self.btn_reset = Button(bx, 195, bw2, 28, "Reset View", Config.ACCENT_COLOR)
        self.btn_fit = Button(bx + bw2 + 10, 195, bw2, 28, "Fit Window", Config.SUCCESS_COLOR)
        
        # Agent controls (y=255)
        self.input_agents = InputBox(bx + 90, 255, 70, 25, "10")
        self.input_distance = InputBox(bx + 90, 285, 70, 25, "5")
        self.btn_generate = Button(bx, 318, bw, 28, "Generate Agents", Config.WARNING_COLOR)
        
        # LNS2 controls (y=400)
        self.btn_run_lns2 = Button(bx, 400, bw, 28, "Run LNS2", Config.SUCCESS_COLOR)
        self.btn_run_lns2.enabled = False
        
        # Animation controls (y=485)
        self.btn_play = Button(bx, 485, bw2, 28, "Play", Config.ACCENT_COLOR)
        self.btn_play.enabled = False
        self.btn_stop = Button(bx + bw2 + 10, 485, bw2, 28, "Stop", Config.ERROR_COLOR)
        self.btn_stop.enabled = False
        
        # Recording controls (y=570)
        self.btn_record = Button(bx, 570, bw, 28, "Record Video", (180, 50, 50))
        self.btn_record.enabled = False
        self.is_recording = False
        self.record_status = ""
        
        self.map_info = None
        self.map_name = ""
        self.zoom_level = 1.0
        self.num_agents = 0
        self.lns2_status = "Not started"
        self.animation_timestep = 0
        self.animation_makespan = 0
    
    def set_map_info(self, info, name):
        self.map_info = info
        self.map_name = name
    
    def handle_event(self, event):
        self.input_agents.handle_event(event)
        self.input_distance.handle_event(event)
        
        if self.btn_reset.handle_event(event): return 'reset'
        if self.btn_fit.handle_event(event): return 'fit'
        if self.btn_generate.handle_event(event): return 'generate'
        if self.btn_run_lns2.handle_event(event): return 'run_lns2'
        if self.btn_play.handle_event(event): return 'play'
        if self.btn_stop.handle_event(event): return 'stop'
        if self.btn_record.handle_event(event): return 'record'
        return None
    
    def draw(self, surface):
        pygame.draw.rect(surface, Config.PANEL_BG, self.rect)
        pygame.draw.line(surface, Config.PANEL_BORDER, (self.rect.x, 0), (self.rect.x, self.rect.height), 2)
        
        y = 12
        x = self.rect.x + 12
        pw = self.rect.width - 24  # panel interior width
        
        # ── Map Information ──
        title = self.font_title.render("Map Information", True, Config.TEXT_COLOR)
        surface.blit(title, (x, y))
        y += 22
        
        if self.map_info:
            name = self.font_normal.render(f"{self.map_name}", True, Config.ACCENT_COLOR)
            surface.blit(name, (x, y))
            y += 18
            
            dims = self.font_normal.render(f"Size: {self.map_info['width']} x {self.map_info['height']}", True, Config.TEXT_COLOR)
            surface.blit(dims, (x, y))
            y += 18
            
            walkable = self.font_normal.render(f"Walkable: {self.map_info['walkable_count']:,} ({self.map_info['walkable_percent']:.1f}%)", True, Config.SUCCESS_COLOR)
            surface.blit(walkable, (x, y))
            y += 18
            
            zoom = self.font_normal.render(f"Zoom: {self.zoom_level:.0%}", True, Config.WARNING_COLOR)
            surface.blit(zoom, (x, y))
        
        # ── View Controls ──
        y = 165
        pygame.draw.line(surface, Config.PANEL_BORDER, (x, y), (x + pw, y), 1)
        y += 8
        
        view_title = self.font_title.render("View Controls", True, Config.TEXT_COLOR)
        surface.blit(view_title, (x, y))
        
        self.btn_reset.draw(surface)
        self.btn_fit.draw(surface)
        
        # ── Agent Controls ──
        y = 232
        pygame.draw.line(surface, Config.PANEL_BORDER, (x, y), (x + pw, y), 1)
        y += 8
        
        agent_title = self.font_title.render("Agent Controls", True, Config.TEXT_COLOR)
        surface.blit(agent_title, (x, y))
        y += 20
        
        agents_label = self.font_normal.render("Num Agents:", True, Config.TEXT_COLOR)
        surface.blit(agents_label, (x, y + 3))
        self.input_agents.draw(surface)
        y += 30
        
        dist_label = self.font_normal.render("Min Distance:", True, Config.TEXT_COLOR)
        surface.blit(dist_label, (x, y + 3))
        self.input_distance.draw(surface)
        
        self.btn_generate.draw(surface)
        
        # ── LNS2 Algorithm ──
        y = 355
        pygame.draw.line(surface, Config.PANEL_BORDER, (x, y), (x + pw, y), 1)
        y += 15
        
        lns2_title = self.font_title.render("LNS2 Algorithm", True, Config.TEXT_COLOR)
        surface.blit(lns2_title, (x, y))
        
        self.btn_run_lns2.draw(surface)
        
        status = self.font_small.render(f"Status: {self.lns2_status}", True, Config.TEXT_SECONDARY)
        surface.blit(status, (x, 435))
        
        # ── Animation ──
        y = 450
        pygame.draw.line(surface, Config.PANEL_BORDER, (x, y), (x + pw, y), 1)
        y += 12
        
        anim_title = self.font_title.render("Animation", True, Config.TEXT_COLOR)
        surface.blit(anim_title, (x, y))
        
        self.btn_play.draw(surface)
        self.btn_stop.draw(surface)
        
        if self.animation_makespan > 0:
            progress = self.font_small.render(f"Step: {self.animation_timestep}/{self.animation_makespan}", True, Config.TEXT_SECONDARY)
            surface.blit(progress, (x, 515))
        
        # ── Recording ──
        y = 530
        pygame.draw.line(surface, Config.PANEL_BORDER, (x, y), (x + pw, y), 1)
        y += 12
        
        record_title = self.font_title.render("Recording", True, Config.TEXT_COLOR)
        surface.blit(record_title, (x, y))
        
        self.btn_record.draw(surface)
        
        if self.record_status:
            status = self.font_small.render(self.record_status, True, Config.TEXT_SECONDARY)
            surface.blit(status, (x, 600))
        
        if self.is_recording:
            rec_indicator = self.font_normal.render("REC", True, Config.ERROR_COLOR)
            surface.blit(rec_indicator, (x + pw - 30, 610))
        
        # Agents info
        if self.num_agents > 0:
            agents_info = self.font_normal.render(f"Agents: {self.num_agents}", True, Config.SUCCESS_COLOR)
            surface.blit(agents_info, (x, 615))
        
        # ── Controls Help ──
        y = 635
        pygame.draw.line(surface, Config.PANEL_BORDER, (x, y), (x + pw, y), 1)
        y += 8
        
        help_title = self.font_title.render("Controls", True, Config.TEXT_COLOR)
        surface.blit(help_title, (x, y))
        y += 18
        
        controls = ["Scroll: Zoom", "Drag: Pan", "R: Reset  F: Fit", "Space: Play/Pause", "ESC: Exit"]
        for ctrl in controls:
            text = self.font_small.render(ctrl, True, Config.TEXT_SECONDARY)
            surface.blit(text, (x, y))
            y += 16

# ============================================================================
# MAP RENDERER
# ============================================================================

class MapRenderer:
    def __init__(self, grid, area_rect):
        self.grid = grid
        self.area_rect = area_rect
        self.info = get_map_info(grid)
        self.walkable_cells = set(get_walkable_cells(grid))
        
        self.base_cell_size = self._calculate_fit_cell_size()
        self.zoom = 1.0
        self.offset_x = 0
        self.offset_y = 0
        
        self.is_dragging = False
        self.drag_start = None
        self.offset_at_drag_start = (0, 0)
        
        self._render_cache = None
        self._cache_zoom = None
        
        # Agent data
        self.agents = []
        self.paths = []
        self.agent_colors = []
        self.agent_positions = []
    
    def _calculate_fit_cell_size(self):
        available_width = self.area_rect.width - Config.MAP_AREA_PADDING * 2
        available_height = self.area_rect.height - Config.MAP_AREA_PADDING * 2
        
        cell_by_width = available_width / self.info['width']
        cell_by_height = available_height / self.info['height']
        
        return min(cell_by_width, cell_by_height)
    
    @property
    def cell_size(self):
        return self.base_cell_size * self.zoom
    
    @property
    def map_pixel_width(self):
        return self.info['width'] * self.cell_size
    
    @property
    def map_pixel_height(self):
        return self.info['height'] * self.cell_size
    
    def reset_view(self):
        self.zoom = 1.0
        self.offset_x = 0
        self.offset_y = 0
        self._render_cache = None
    
    def fit_to_window(self):
        self.base_cell_size = self._calculate_fit_cell_size()
        self.zoom = 1.0
        self.offset_x = 0
        self.offset_y = 0
        self._render_cache = None
    
    def set_agents(self, agents):
        self.agents = agents
        self.agent_colors = generate_agent_colors(len(agents))
        self.agent_positions = [(a['start'][0], a['start'][1]) for a in agents]
        self._render_cache = None
    
    def set_paths(self, paths):
        self.paths = paths
        if self.agents:
            self.agent_positions = [(a['start'][0], a['start'][1]) for a in self.agents]
    
    def update_positions(self, timestep):
        for i, path in enumerate(self.paths):
            if i < len(self.agent_positions) and timestep < len(path):
                row, col = path[timestep][:2]
                x, y = col, row
                if (x, y) in self.walkable_cells:
                    self.agent_positions[i] = (x, y)
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEWHEEL:
            mouse_pos = pygame.mouse.get_pos()
            if self.area_rect.collidepoint(mouse_pos):
                old_zoom = self.zoom
                if event.y > 0:
                    self.zoom = min(self.zoom * (1 + Config.ZOOM_STEP), Config.MAX_ZOOM)
                else:
                    self.zoom = max(self.zoom / (1 + Config.ZOOM_STEP), Config.MIN_ZOOM)
                
                if old_zoom != self.zoom:
                    zoom_factor = self.zoom / old_zoom
                    self.offset_x = self.offset_x * zoom_factor
                    self.offset_y = self.offset_y * zoom_factor
                    self._render_cache = None
                return True
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.area_rect.collidepoint(event.pos):
                self.is_dragging = True
                self.drag_start = event.pos
                self.offset_at_drag_start = (self.offset_x, self.offset_y)
                return True
        
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                self.is_dragging = False
        
        elif event.type == pygame.MOUSEMOTION:
            if self.is_dragging:
                dx = event.pos[0] - self.drag_start[0]
                dy = event.pos[1] - self.drag_start[1]
                self.offset_x = self.offset_at_drag_start[0] + dx
                self.offset_y = self.offset_at_drag_start[1] + dy
                return True
        
        return False
    
    def _render_to_surface(self):
        cell_size = self.cell_size
        width = int(self.map_pixel_width)
        height = int(self.map_pixel_height)
        
        if width <= 0 or height <= 0:
            return None
        
        surface = pygame.Surface((width, height))
        surface.fill(Config.BG_COLOR)
        
        for y, row in enumerate(self.grid):
            for x, cell in enumerate(row):
                color = Config.CELL_COLORS.get(cell, (128, 128, 128))
                rect = pygame.Rect(int(x * cell_size), int(y * cell_size), max(1, int(cell_size)), max(1, int(cell_size)))
                pygame.draw.rect(surface, color, rect)
        
        if cell_size > Config.SHOW_GRID_THRESHOLD:
            for x in range(self.info['width'] + 1):
                px = int(x * cell_size)
                pygame.draw.line(surface, Config.GRID_LINE_COLOR, (px, 0), (px, height), 1)
            for y in range(self.info['height'] + 1):
                py = int(y * cell_size)
                pygame.draw.line(surface, Config.GRID_LINE_COLOR, (0, py), (width, py), 1)
        
        return surface
    
    def draw(self, screen):
        if self._render_cache is None or self._cache_zoom != self.zoom:
            self._render_cache = self._render_to_surface()
            self._cache_zoom = self.zoom
        
        if self._render_cache is None:
            return
        
        map_x = self.area_rect.centerx - self.map_pixel_width / 2 + self.offset_x
        map_y = self.area_rect.centery - self.map_pixel_height / 2 + self.offset_y
        
        screen.set_clip(self.area_rect)
        screen.blit(self._render_cache, (map_x, map_y))
        
        cell_size = self.cell_size
        
        # Draw goals
        for i, agent in enumerate(self.agents):
            if i < len(self.agent_colors):
                gx, gy = agent['goal']
                cx = map_x + gx * cell_size + cell_size / 2
                cy = map_y + gy * cell_size + cell_size / 2
                radius = max(int(cell_size * 0.4), 4)
                pygame.draw.circle(screen, self.agent_colors[i], (int(cx), int(cy)), radius, 2)
        
        # Draw agents
        for i, pos in enumerate(self.agent_positions):
            if i < len(self.agent_colors):
                x, y = pos
                cx = map_x + x * cell_size + cell_size / 2
                cy = map_y + y * cell_size + cell_size / 2
                radius = max(int(cell_size * 0.4), 5)
                pygame.draw.circle(screen, self.agent_colors[i], (int(cx), int(cy)), radius)
                pygame.draw.circle(screen, (0, 0, 0), (int(cx), int(cy)), radius, 1)
        
        screen.set_clip(None)
        pygame.draw.rect(screen, Config.PANEL_BORDER, self.area_rect, 2, border_radius=6)

# ============================================================================
# MAIN APPLICATION
# ============================================================================

class LNS2Viewer:
    def __init__(self, map_path):
        pygame.init()
        pygame.display.set_caption(f"LNS2 Map Viewer - {os.path.basename(map_path)}")
        
        self.screen = pygame.display.set_mode((Config.WINDOW_WIDTH, Config.WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        
        self.map_path = map_path
        self.grid = read_map_file(map_path)
        self.map_info = get_map_info(self.grid)
        self.walkable_cells = get_walkable_cells(self.grid)
        
        map_area = pygame.Rect(
            Config.MAP_AREA_PADDING,
            Config.MAP_AREA_PADDING,
            Config.WINDOW_WIDTH - Config.INFO_PANEL_WIDTH - Config.MAP_AREA_PADDING * 2,
            Config.WINDOW_HEIGHT - Config.MAP_AREA_PADDING * 2
        )
        
        self.map_renderer = MapRenderer(self.grid, map_area)
        self.info_panel = InfoPanel(
            Config.WINDOW_WIDTH - Config.INFO_PANEL_WIDTH,
            Config.INFO_PANEL_WIDTH,
            Config.WINDOW_HEIGHT
        )
        self.info_panel.set_map_info(self.map_info, os.path.basename(map_path))
        
        self.running = True
        self.animating = False
        self.timestep = 0
        self.makespan = 0
        self.animation_speed = 8
        self.frame_count = 0
        
        # LNS2 parameters (can be set from command line)
        self.lns2_seed = 1234
        self.lns2_time_limit = 30.0
        self.lns2_local_agents = 8
        
        # Recording state
        self.is_recording = False
        self.video_recorder = None
        self.video_output = "lns2_recording.mp4"
        self.video_fps = 15
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_r:
                    self.map_renderer.reset_view()
                elif event.key == pygame.K_f:
                    self.map_renderer.fit_to_window()
                elif event.key == pygame.K_SPACE:
                    if self.makespan > 0:
                        self.animating = not self.animating
            
            action = self.info_panel.handle_event(event)
            if action == 'reset':
                self.map_renderer.reset_view()
            elif action == 'fit':
                self.map_renderer.fit_to_window()
            elif action == 'generate':
                self.generate_agents()
            elif action == 'run_lns2':
                self.run_lns2()
            elif action == 'play':
                self.animating = True
                self.info_panel.btn_play.enabled = False
                self.info_panel.btn_stop.enabled = True
            elif action == 'stop':
                self.animating = False
                self.info_panel.btn_play.enabled = True
                self.info_panel.btn_stop.enabled = False
            elif action == 'record':
                self.start_recording()
            
            self.map_renderer.handle_event(event)
        
        self.info_panel.zoom_level = self.map_renderer.zoom
    
    def generate_agents(self):
        num_agents = self.info_panel.input_agents.get_value(10)
        min_dist = self.info_panel.input_distance.get_value(5)
        
        print(f"Generating {num_agents} agents with min_dist={min_dist}...")
        
        agents = generate_random_agents(self.walkable_cells, num_agents, min_dist)
        
        print(f"Generated {len(agents)} agents successfully")
        for i, agent in enumerate(agents[:5]):  # Show first 5
            print(f"  Agent {agent['id']}: start={agent['start']} -> goal={agent['goal']}")
        if len(agents) > 5:
            print(f"  ... and {len(agents) - 5} more agents")
        
        self.map_renderer.set_agents(agents)
        self.info_panel.num_agents = len(agents)
        self.info_panel.btn_run_lns2.enabled = len(agents) > 0 and LNS2_AVAILABLE
        self.info_panel.lns2_status = f"{len(agents)} agents generated"
        
        # Reset animation
        self.animating = False
        self.timestep = 0
        self.makespan = 0
        self.info_panel.btn_play.enabled = False
        self.info_panel.btn_stop.enabled = False
    
    def run_lns2(self):
        if not self.map_renderer.agents:
            print("Error: No agents to run LNS2")
            return
        
        num_agents = len(self.map_renderer.agents)
        print(f"Running LNS2 with {num_agents} agents...")
        print(f"  Seed: {self.lns2_seed}")
        print(f"  Time limit: {self.lns2_time_limit}s")
        print(f"  Local agents: {self.lns2_local_agents}")
        
        self.info_panel.lns2_status = "Running..."
        pygame.display.flip()
        
        import time
        start_time = time.time()
        
        paths, success, collisions, makespan, runtime = run_lns2(
            self.grid, self.map_renderer.agents,
            seed=self.lns2_seed,
            time_limit=self.lns2_time_limit,
            local_agents=self.lns2_local_agents
        )
        
        elapsed = time.time() - start_time
        
        if paths:
            self.map_renderer.set_paths(paths)
            self.makespan = max(len(p) for p in paths) if paths else 0
            self.timestep = 0
            
            print(f"LNS2 Result:")
            print(f"  Success: {success}")
            print(f"  Collisions: {collisions}")
            print(f"  Makespan: {makespan}")
            print(f"  LNS2 runtime: {runtime:.3f}s")
            print(f"  Total time: {elapsed:.3f}s")
            
            self.info_panel.lns2_status = f"Done! makespan={makespan}"
            self.info_panel.animation_makespan = self.makespan
            self.info_panel.btn_play.enabled = True
            self.info_panel.btn_record.enabled = VIDEO_AVAILABLE
        else:
            print("LNS2 failed!")
            self.info_panel.lns2_status = "Failed"
    
    def update_animation(self):
        if self.animating and self.makespan > 0:
            self.frame_count += 1
            if self.frame_count >= self.animation_speed:
                self.timestep += 1
                if self.timestep >= self.makespan:
                    self.timestep = 0
                self.frame_count = 0
                self.map_renderer.update_positions(self.timestep)
                self.info_panel.animation_timestep = self.timestep
    
    def start_recording(self):
        """Record animation to video file"""
        if not VIDEO_AVAILABLE:
            print("Error: VideoRecorder not available")
            self.info_panel.record_status = "VideoRecorder not available"
            return
        
        if self.makespan <= 0:
            print("Error: No paths to record")
            self.info_panel.record_status = "No paths to record"
            return
        
        # Create output directory
        from datetime import datetime
        result_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "result_record")
        os.makedirs(result_dir, exist_ok=True)
        
        # Generate unique filename
        map_name = os.path.splitext(os.path.basename(self.map_path))[0]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = os.path.join(result_dir, f"{map_name}_{timestamp}.mp4")
        
        print("="*60)
        print("RECORDING VIDEO")
        print("="*60)
        print(f"Output: {output_file}")
        print(f"FPS: {self.video_fps}")
        print(f"Frames: {self.makespan}")
        print(f"Duration: ~{self.makespan / self.video_fps:.1f}s")
        
        self.info_panel.is_recording = True
        self.info_panel.record_status = "Recording..."
        self.info_panel.btn_record.enabled = False
        pygame.display.flip()
        
        try:
            recorder = VideoRecorder(output_file, fps=self.video_fps)
            
            # Reset to start
            self.map_renderer.update_positions(0)
            
            for timestep in range(self.makespan):
                # Update positions
                self.map_renderer.update_positions(timestep)
                self.info_panel.animation_timestep = timestep
                
                # Draw frame
                self.screen.fill(Config.BG_COLOR)
                self.map_renderer.draw(self.screen)
                self.info_panel.draw(self.screen)
                pygame.display.flip()
                
                # Add frame to video
                recorder.add_frame(self.screen)
                
                # Progress
                if (timestep + 1) % max(1, self.makespan // 10) == 0:
                    progress = (timestep + 1) / self.makespan * 100
                    print(f"  Progress: {timestep+1}/{self.makespan} ({progress:.0f}%)")
                    self.info_panel.record_status = f"Recording {progress:.0f}%"
            
            recorder.save()
            
            print(f"Video saved: {output_file}")
            self.info_panel.record_status = f"Saved: {os.path.basename(output_file)}"
            
        except Exception as e:
            print(f"Recording error: {e}")
            self.info_panel.record_status = f"Error: {e}"
        
        finally:
            self.info_panel.is_recording = False
            self.info_panel.btn_record.enabled = True
            self.timestep = 0
            self.map_renderer.update_positions(0)
            self.info_panel.animation_timestep = 0
    
    def draw(self):
        self.screen.fill(Config.BG_COLOR)
        self.map_renderer.draw(self.screen)
        self.info_panel.draw(self.screen)
        pygame.display.flip()
    
    def run(self):
        while self.running:
            self.handle_events()
            self.update_animation()
            self.draw()
            self.clock.tick(60)
        
        pygame.quit()

# ============================================================================
# ENTRY POINT
# ============================================================================

def print_header(text):
    """Print formatted header"""
    print("=" * 60)
    print(text)
    print("=" * 60)

def main():
    parser = argparse.ArgumentParser(
        description='LNS2 Integrated Map Viewer - Visualization and Pathfinding',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 tools/lns2_viewer.py --map Map/den312d_map3.map
  python3 tools/lns2_viewer.py --map Map/den312d_map3.map --agents 20 --min_dist 10
  python3 tools/lns2_viewer.py --map Map/den520d_map4.map --agents 50 --time_limit 60
        """
    )
    
    # Map arguments
    parser.add_argument('--map', '-m', type=str, required=True,
                       help='Path to .map file')
    
    # Agent arguments
    parser.add_argument('--agents', '-n', type=int, default=10,
                       help='Number of agents to generate (default: 10)')
    parser.add_argument('--min_dist', type=int, default=5,
                       help='Minimum distance between start and goal (default: 5)')
    parser.add_argument('--seed', type=int, default=None,
                       help='Random seed for agent generation')
    
    # LNS2 arguments
    parser.add_argument('--lns2_seed', type=int, default=1234,
                       help='Random seed for LNS2 algorithm (default: 1234)')
    parser.add_argument('--time_limit', type=float, default=30.0,
                       help='Time limit for LNS2 in seconds (default: 30.0)')
    parser.add_argument('--local_agents', type=int, default=8,
                       help='Number of local agents for replanning (default: 8)')
    
    # Visualization arguments
    parser.add_argument('--animation_speed', type=int, default=8,
                       help='Frames per timestep, higher = slower (default: 8)')
    parser.add_argument('--auto_run', action='store_true',
                       help='Auto generate agents and run LNS2 on start')
    
    # Video recording arguments
    parser.add_argument('--record', action='store_true',
                       help='Auto record video after LNS2 completes')
    parser.add_argument('--output', type=str, default=None,
                       help='Output video filename (default: auto-generated)')
    parser.add_argument('--video_fps', type=int, default=15,
                       help='Video frames per second (default: 15)')
    
    args = parser.parse_args()
    
    # Set random seed if provided
    if args.seed is not None:
        random.seed(args.seed)
    
    # Validate map file
    if not os.path.exists(args.map):
        print(f"Error: Map file not found: {args.map}")
        sys.exit(1)
    
    # Print startup info
    print_header("LNS2 INTEGRATED MAP VIEWER")
    print(f"Map file: {args.map}")
    print(f"Agents: {args.agents}")
    print(f"Min distance: {args.min_dist}")
    print(f"LNS2 seed: {args.lns2_seed}")
    print(f"Time limit: {args.time_limit}s")
    print(f"Local agents: {args.local_agents}")
    print(f"Animation speed: {args.animation_speed}")
    print(f"Video FPS: {args.video_fps}")
    print(f"LNS2 available: {LNS2_AVAILABLE}")
    print(f"Video available: {VIDEO_AVAILABLE}")
    print()
    
    # Load map
    print("Loading map...")
    grid = read_map_file(args.map)
    height = len(grid)
    width = len(grid[0]) if height > 0 else 0
    walkable = get_walkable_cells(grid)
    
    print(f"Map size: {width} x {height}")
    print(f"Total cells: {width * height:,}")
    print(f"Walkable cells: {len(walkable):,} ({len(walkable) / (width * height) * 100:.1f}%)")
    print()
    
    # Create viewer with arguments
    viewer = LNS2Viewer(args.map)
    viewer.animation_speed = args.animation_speed
    
    # Set default values in UI
    viewer.info_panel.input_agents.text = str(args.agents)
    viewer.info_panel.input_distance.text = str(args.min_dist)
    
    # Store LNS2 parameters
    viewer.lns2_seed = args.lns2_seed
    viewer.lns2_time_limit = args.time_limit
    viewer.lns2_local_agents = args.local_agents
    
    # Store video parameters
    viewer.video_fps = args.video_fps
    if args.output:
        viewer.video_output = args.output
    
    # Auto run if requested
    if args.auto_run:
        print_header("AUTO GENERATING AGENTS")
        viewer.generate_agents()
        print(f"Generated {len(viewer.map_renderer.agents)} agents")
        
        if LNS2_AVAILABLE and len(viewer.map_renderer.agents) > 0:
            print_header("AUTO RUNNING LNS2")
            viewer.run_lns2()
            print(f"LNS2 completed: makespan={viewer.makespan}")
            
            # Auto record if requested
            if args.record and viewer.makespan > 0:
                viewer.start_recording()
        print()
    
    print_header("STARTING VISUALIZATION")
    print("Controls:")
    print("  - Scroll: Zoom in/out")
    print("  - Drag: Pan the map")
    print("  - R: Reset view")
    print("  - F: Fit to window")
    print("  - Space: Play/Pause animation")
    print("  - ESC: Exit")
    print()
    
    viewer.run()
    
    print()
    print_header("SESSION ENDED")
    print("Goodbye!")

if __name__ == '__main__':
    main()

