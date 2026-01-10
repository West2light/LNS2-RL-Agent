#!/usr/bin/env python3
"""
Enhanced Map Viewer - Modern pygame-based map visualization
Supports any map size with automatic scaling, zoom/pan, and info panel
"""

import pygame
import sys
import os
import math
import argparse

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.map_loader import read_map_file, get_walkable_cells

# ============================================================================
# CONFIGURATION - Easily adjustable for different setups
# ============================================================================

class Config:
    """Centralized configuration for easy customization"""
    
    # Window settings
    WINDOW_WIDTH = 1600
    WINDOW_HEIGHT = 900
    INFO_PANEL_WIDTH = 350
    MAP_AREA_PADDING = 20
    
    # Zoom settings
    MIN_ZOOM = 0.1
    MAX_ZOOM = 10.0
    ZOOM_STEP = 0.15
    
    # Colors - Dark theme
    BG_COLOR = (25, 25, 35)
    PANEL_BG = (35, 35, 50)
    PANEL_BORDER = (60, 60, 80)
    TEXT_COLOR = (220, 220, 230)
    TEXT_SECONDARY = (150, 150, 170)
    ACCENT_COLOR = (100, 150, 255)
    SUCCESS_COLOR = (80, 200, 120)
    WARNING_COLOR = (255, 180, 80)
    
    # Map cell colors
    CELL_COLORS = {
        '.': (60, 180, 120),    # Walkable - Green
        '@': (45, 45, 60),      # Obstacle - Dark
        'T': (80, 60, 40),      # Tree - Brown
        'S': (60, 100, 80),     # Swamp - Dark green
        'W': (50, 80, 140),     # Water - Blue
    }
    
    # Grid settings
    GRID_LINE_COLOR = (40, 40, 55)
    SHOW_GRID_THRESHOLD = 4  # Show grid lines when cell_size > this value

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_map_info(grid):
    """Get comprehensive map information"""
    height = len(grid)
    width = len(grid[0]) if height > 0 else 0
    
    # Count cell types
    cell_counts = {}
    for row in grid:
        for cell in row:
            cell_counts[cell] = cell_counts.get(cell, 0) + 1
    
    walkable_count = cell_counts.get('.', 0)
    total_cells = width * height
    walkable_percent = (walkable_count / total_cells * 100) if total_cells > 0 else 0
    
    return {
        'width': width,
        'height': height,
        'total_cells': total_cells,
        'walkable_count': walkable_count,
        'walkable_percent': walkable_percent,
        'cell_counts': cell_counts,
        'aspect_ratio': width / height if height > 0 else 1
    }

# ============================================================================
# UI COMPONENTS
# ============================================================================

class Button:
    """Simple button component"""
    def __init__(self, x, y, width, height, text, color=None, hover_color=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color or Config.ACCENT_COLOR
        self.hover_color = hover_color or tuple(min(c + 30, 255) for c in self.color)
        self.is_hovered = False
        self.font = pygame.font.SysFont('segoeui', 14, bold=True)
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False
    
    def draw(self, surface):
        color = self.hover_color if self.is_hovered else self.color
        
        # Draw rounded rectangle
        pygame.draw.rect(surface, color, self.rect, border_radius=6)
        
        # Draw text
        text_surf = self.font.render(self.text, True, (255, 255, 255))
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

class InfoPanel:
    """Right-side information panel"""
    def __init__(self, x, width, height):
        self.rect = pygame.Rect(x, 0, width, height)
        self.font_title = pygame.font.SysFont('segoeui', 18, bold=True)
        self.font_normal = pygame.font.SysFont('segoeui', 14)
        self.font_small = pygame.font.SysFont('segoeui', 12)
        
        # Buttons
        btn_y = height - 180
        self.btn_reset = Button(x + 20, btn_y, 150, 36, "Reset View", Config.ACCENT_COLOR)
        self.btn_fit = Button(x + 180, btn_y, 150, 36, "Fit to Window", Config.SUCCESS_COLOR)
        
        self.map_info = None
        self.map_name = "No map loaded"
        self.zoom_level = 1.0
    
    def set_map_info(self, info, name):
        self.map_info = info
        self.map_name = name
    
    def set_zoom(self, zoom):
        self.zoom_level = zoom
    
    def handle_event(self, event):
        if self.btn_reset.handle_event(event):
            return 'reset'
        if self.btn_fit.handle_event(event):
            return 'fit'
        return None
    
    def draw(self, surface):
        # Panel background
        pygame.draw.rect(surface, Config.PANEL_BG, self.rect)
        pygame.draw.line(surface, Config.PANEL_BORDER, 
                        (self.rect.x, 0), (self.rect.x, self.rect.height), 2)
        
        y = 25
        x = self.rect.x + 20
        
        # Title
        title = self.font_title.render("Map Information", True, Config.TEXT_COLOR)
        surface.blit(title, (x, y))
        y += 35
        
        # Separator
        pygame.draw.line(surface, Config.PANEL_BORDER, (x, y), (x + 310, y), 1)
        y += 15
        
        if self.map_info:
            # Map name
            name_text = self.font_normal.render(f"{self.map_name}", True, Config.ACCENT_COLOR)
            surface.blit(name_text, (x, y))
            y += 30
            
            # Dimensions
            dims = self.font_normal.render(
                f"Size: {self.map_info['width']} × {self.map_info['height']}", 
                True, Config.TEXT_COLOR)
            surface.blit(dims, (x, y))
            y += 25
            
            # Total cells
            total = self.font_normal.render(
                f"Total cells: {self.map_info['total_cells']:,}", 
                True, Config.TEXT_COLOR)
            surface.blit(total, (x, y))
            y += 25
            
            # Walkable cells
            walkable = self.font_normal.render(
                f"Walkable: {self.map_info['walkable_count']:,} ({self.map_info['walkable_percent']:.1f}%)", 
                True, Config.SUCCESS_COLOR)
            surface.blit(walkable, (x, y))
            y += 25
            
            # Aspect ratio
            aspect = self.font_normal.render(
                f"Aspect ratio: {self.map_info['aspect_ratio']:.2f}", 
                True, Config.TEXT_COLOR)
            surface.blit(aspect, (x, y))
            y += 35
            
            # Zoom level
            zoom_text = self.font_normal.render(
                f"Zoom: {self.zoom_level:.0%}", 
                True, Config.WARNING_COLOR)
            surface.blit(zoom_text, (x, y))
            y += 40
            
            # Separator
            pygame.draw.line(surface, Config.PANEL_BORDER, (x, y), (x + 310, y), 1)
            y += 20
            
            # Legend title
            legend_title = self.font_title.render("Cell Types", True, Config.TEXT_COLOR)
            surface.blit(legend_title, (x, y))
            y += 30
            
            # Cell type legend
            for cell_type, count in sorted(self.map_info['cell_counts'].items()):
                color = Config.CELL_COLORS.get(cell_type, (128, 128, 128))
                
                # Color box
                pygame.draw.rect(surface, color, (x, y, 20, 20), border_radius=3)
                pygame.draw.rect(surface, Config.PANEL_BORDER, (x, y, 20, 20), 1, border_radius=3)
                
                # Label
                label_map = {'.': 'Walkable', '@': 'Obstacle', 'T': 'Tree', 'S': 'Swamp', 'W': 'Water'}
                label = label_map.get(cell_type, cell_type)
                pct = count / self.map_info['total_cells'] * 100
                text = self.font_small.render(f"'{cell_type}' {label}: {count:,} ({pct:.1f}%)", True, Config.TEXT_SECONDARY)
                surface.blit(text, (x + 30, y + 2))
                y += 28
            
            y += 20
            
            # Separator
            pygame.draw.line(surface, Config.PANEL_BORDER, (x, y), (x + 310, y), 1)
            y += 20
            
            # Controls help
            help_title = self.font_title.render("Controls", True, Config.TEXT_COLOR)
            surface.blit(help_title, (x, y))
            y += 30
            
            controls = [
                "Scroll: Zoom in/out",
                "Drag: Pan the map",
                "R: Reset view",
                "F: Fit to window",
                "ESC: Exit"
            ]
            for ctrl in controls:
                text = self.font_small.render(ctrl, True, Config.TEXT_SECONDARY)
                surface.blit(text, (x, y))
                y += 22
        
        # Draw buttons
        self.btn_reset.draw(surface)
        self.btn_fit.draw(surface)

# ============================================================================
# MAP RENDERER
# ============================================================================

class MapRenderer:
    """Handles map rendering with zoom/pan"""
    
    def __init__(self, grid, area_rect):
        self.grid = grid
        self.area_rect = area_rect
        self.info = get_map_info(grid)
        
        # Calculate initial scale to fit map in area
        self.base_cell_size = self._calculate_fit_cell_size()
        self.zoom = 1.0
        
        # Pan offset (in pixels, from center)
        self.offset_x = 0
        self.offset_y = 0
        
        # Dragging state
        self.is_dragging = False
        self.drag_start = None
        self.offset_at_drag_start = (0, 0)
        
        # Pre-render map surface for performance
        self._render_cache = None
        self._cache_zoom = None
    
    def _calculate_fit_cell_size(self):
        """Calculate cell size to fit map in view area"""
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
        """Reset to default view"""
        self.zoom = 1.0
        self.offset_x = 0
        self.offset_y = 0
        self._render_cache = None
    
    def fit_to_window(self):
        """Fit map to window"""
        self.base_cell_size = self._calculate_fit_cell_size()
        self.zoom = 1.0
        self.offset_x = 0
        self.offset_y = 0
        self._render_cache = None
    
    def handle_event(self, event):
        """Handle zoom/pan events"""
        if event.type == pygame.MOUSEWHEEL:
            # Only zoom if mouse is in map area
            mouse_pos = pygame.mouse.get_pos()
            if self.area_rect.collidepoint(mouse_pos):
                old_zoom = self.zoom
                
                # Calculate zoom
                if event.y > 0:  # Scroll up - zoom in
                    self.zoom = min(self.zoom * (1 + Config.ZOOM_STEP), Config.MAX_ZOOM)
                else:  # Scroll down - zoom out
                    self.zoom = max(self.zoom / (1 + Config.ZOOM_STEP), Config.MIN_ZOOM)
                
                # Zoom towards mouse position
                if old_zoom != self.zoom:
                    # Calculate mouse position relative to map center
                    center_x = self.area_rect.centerx + self.offset_x
                    center_y = self.area_rect.centery + self.offset_y
                    
                    # Adjust offset to zoom toward mouse
                    zoom_factor = self.zoom / old_zoom
                    self.offset_x = (center_x - mouse_pos[0]) * (zoom_factor - 1) + self.offset_x * zoom_factor
                    self.offset_y = (center_y - mouse_pos[1]) * (zoom_factor - 1) + self.offset_y * zoom_factor
                    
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
                return True
        
        elif event.type == pygame.MOUSEMOTION:
            if self.is_dragging:
                dx = event.pos[0] - self.drag_start[0]
                dy = event.pos[1] - self.drag_start[1]
                self.offset_x = self.offset_at_drag_start[0] + dx
                self.offset_y = self.offset_at_drag_start[1] + dy
                return True
        
        return False
    
    def _render_to_surface(self):
        """Render map to a surface (cached for performance)"""
        cell_size = self.cell_size
        
        # Create surface
        width = int(self.map_pixel_width)
        height = int(self.map_pixel_height)
        
        if width <= 0 or height <= 0:
            return None
        
        surface = pygame.Surface((width, height))
        surface.fill(Config.BG_COLOR)
        
        # Draw cells
        for y, row in enumerate(self.grid):
            for x, cell in enumerate(row):
                color = Config.CELL_COLORS.get(cell, (128, 128, 128))
                rect = pygame.Rect(
                    int(x * cell_size),
                    int(y * cell_size),
                    max(1, int(cell_size)),
                    max(1, int(cell_size))
                )
                pygame.draw.rect(surface, color, rect)
        
        # Draw grid lines if zoomed in enough
        if cell_size > Config.SHOW_GRID_THRESHOLD:
            for x in range(self.info['width'] + 1):
                px = int(x * cell_size)
                pygame.draw.line(surface, Config.GRID_LINE_COLOR, (px, 0), (px, height), 1)
            for y in range(self.info['height'] + 1):
                py = int(y * cell_size)
                pygame.draw.line(surface, Config.GRID_LINE_COLOR, (0, py), (width, py), 1)
        
        return surface
    
    def draw(self, screen):
        """Draw the map to screen"""
        # Check if we need to re-render
        if self._render_cache is None or self._cache_zoom != self.zoom:
            self._render_cache = self._render_to_surface()
            self._cache_zoom = self.zoom
        
        if self._render_cache is None:
            return
        
        # Calculate position (centered with offset)
        map_x = self.area_rect.centerx - self.map_pixel_width / 2 + self.offset_x
        map_y = self.area_rect.centery - self.map_pixel_height / 2 + self.offset_y
        
        # Clip to area
        screen.set_clip(self.area_rect)
        screen.blit(self._render_cache, (map_x, map_y))
        screen.set_clip(None)
        
        # Draw border around map area
        pygame.draw.rect(screen, Config.PANEL_BORDER, self.area_rect, 2, border_radius=8)

# ============================================================================
# MAIN APPLICATION
# ============================================================================

class EnhancedMapViewer:
    """Main application class"""
    
    def __init__(self, map_path):
        pygame.init()
        pygame.display.set_caption(f"Enhanced Map Viewer - {os.path.basename(map_path)}")
        
        self.screen = pygame.display.set_mode((Config.WINDOW_WIDTH, Config.WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        
        # Load map
        self.map_path = map_path
        self.grid = read_map_file(map_path)
        self.map_info = get_map_info(self.grid)
        
        # Create UI components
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
            
            # Handle panel events
            action = self.info_panel.handle_event(event)
            if action == 'reset':
                self.map_renderer.reset_view()
            elif action == 'fit':
                self.map_renderer.fit_to_window()
            
            # Handle map renderer events
            self.map_renderer.handle_event(event)
        
        # Update info panel with current zoom
        self.info_panel.set_zoom(self.map_renderer.zoom)
    
    def draw(self):
        self.screen.fill(Config.BG_COLOR)
        
        # Draw map
        self.map_renderer.draw(self.screen)
        
        # Draw info panel
        self.info_panel.draw(self.screen)
        
        pygame.display.flip()
    
    def run(self):
        while self.running:
            self.handle_events()
            self.draw()
            self.clock.tick(60)
        
        pygame.quit()

# ============================================================================
# ENTRY POINT
# ============================================================================

def main():
    parser = argparse.ArgumentParser(description='Enhanced Map Viewer for LNS2-RL')
    parser.add_argument('--map', '-m', type=str, required=True,
                       help='Path to the .map file')
    args = parser.parse_args()
    
    if not os.path.exists(args.map):
        print(f"Error: Map file not found: {args.map}")
        sys.exit(1)
    
    viewer = EnhancedMapViewer(args.map)
    viewer.run()

if __name__ == '__main__':
    main()
