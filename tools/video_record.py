#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module để ghi video từ pygame surface
Hỗ trợ nhiều backend: opencv, imageio, pillow
"""

import os
import sys
from typing import List, Optional, Tuple
import numpy as np

# Thử import các thư viện video
try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    print("Warning: OpenCV không khả dụng. Cài đặt: pip install opencv-python")

try:
    import imageio
    IMAGEIO_AVAILABLE = True
except ImportError:
    IMAGEIO_AVAILABLE = False
    print("Warning: imageio không khả dụng. Cài đặt: pip install imageio imageio-ffmpeg")

try:
    from PIL import Image
    PILLOW_AVAILABLE = True
except ImportError:
    PILLOW_AVAILABLE = False
    print("Warning: Pillow không khả dụng. Cài đặt: pip install Pillow")


class VideoRecorder:
    """
    Class để ghi video từ pygame surface.
    
    Hỗ trợ 3 backend:
    1. OpenCV (cv2) - Nhanh nhất, format đa dạng
    2. imageio - Dễ dùng, hỗ trợ GIF
    3. Pillow - Chỉ cho GIF
    """
    
    def __init__(self, filename: str, fps: int = 30, backend: str = 'auto'):
        """
        Args:
            filename: Tên file output (ví dụ: "output.mp4", "output.avi", "output.gif")
            fps: Frames per second
            backend: 'opencv', 'imageio', 'pillow', hoặc 'auto'
        """
        self.filename = filename
        self.fps = fps
        self.frames: List[np.ndarray] = []
        self.writer = None
        self.width = None
        self.height = None
        
        # Tự động chọn backend
        if backend == 'auto':
            ext = os.path.splitext(filename)[1].lower()
            if ext == '.gif':
                # GIF: imageio > pillow
                if IMAGEIO_AVAILABLE:
                    backend = 'imageio'
                elif PILLOW_AVAILABLE:
                    backend = 'pillow'
                else:
                    raise ImportError("Không có backend nào để ghi GIF. Cài đặt: pip install imageio hoặc pip install Pillow")
            else:
                # MP4/AVI: opencv > imageio > pillow (convert to GIF)
                if CV2_AVAILABLE:
                    backend = 'opencv'
                elif IMAGEIO_AVAILABLE:
                    backend = 'imageio'
                elif PILLOW_AVAILABLE:
                    backend = 'pillow'
                    # Tự động chuyển sang .gif nếu dùng pillow
                    filename = os.path.splitext(filename)[0] + '.gif'
                    self.filename = filename
                    print(f"⚠ Pillow chỉ hỗ trợ GIF. Đổi output thành: {os.path.basename(filename)}")
                else:
                    raise ImportError("Không có backend nào để ghi video. Cài đặt: pip install opencv-python")
        
        self.backend = backend
        self._validate_backend()
        
        print(f"📹 VideoRecorder initialized:")
        print(f"  - File: {filename}")
        print(f"  - FPS: {fps}")
        print(f"  - Backend: {backend}")
    
    def _validate_backend(self):
        """Kiểm tra backend có khả dụng không"""
        if self.backend == 'opencv' and not CV2_AVAILABLE:
            raise ImportError("OpenCV backend yêu cầu: pip install opencv-python")
        elif self.backend == 'imageio' and not IMAGEIO_AVAILABLE:
            raise ImportError("imageio backend yêu cầu: pip install imageio imageio-ffmpeg")
        elif self.backend == 'pillow' and not PILLOW_AVAILABLE:
            raise ImportError("Pillow backend yêu cầu: pip install Pillow")
    
    def add_frame(self, surface):
        """
        Thêm một frame từ pygame surface.
        
        Args:
            surface: pygame.Surface object
        """
        import pygame
        
        # Lấy kích thước
        width, height = surface.get_size()
        
        # Khởi tạo writer nếu chưa có
        if self.writer is None:
            self.width = width
            self.height = height
            self._init_writer()
        
        # Chuyển đổi surface thành numpy array
        # pygame sử dụng (width, height, 3) với RGB
        frame_3d = pygame.surfarray.array3d(surface)
        
        # Chuyển từ (width, height, 3) sang (height, width, 3)
        frame_3d = np.transpose(frame_3d, (1, 0, 2))
        
        # OpenCV sử dụng BGR thay vì RGB
        if self.backend == 'opencv':
            frame_3d = cv2.cvtColor(frame_3d, cv2.COLOR_RGB2BGR)
        
        # Lưu frame
        if self.backend == 'opencv':
            self.writer.write(frame_3d)
        else:
            self.frames.append(frame_3d)
    
    def _init_writer(self):
        """Khởi tạo video writer"""
        if self.backend == 'opencv':
            # Xác định codec
            ext = os.path.splitext(self.filename)[1].lower()
            if ext == '.mp4':
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            elif ext == '.avi':
                fourcc = cv2.VideoWriter_fourcc(*'XVID')
            else:
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            
            self.writer = cv2.VideoWriter(
                self.filename,
                fourcc,
                self.fps,
                (self.width, self.height)
            )
            
            if not self.writer.isOpened():
                raise RuntimeError(f"Không thể mở video writer cho {self.filename}")
    
    def save(self):
        """Lưu video ra file"""
        if self.backend == 'opencv':
            if self.writer is not None:
                self.writer.release()
                print(f"✅ Video đã lưu: {self.filename} ({len(self.frames)} frames)")
        
        elif self.backend == 'imageio':
            if len(self.frames) > 0:
                ext = os.path.splitext(self.filename)[1].lower()
                if ext == '.gif':
                    # GIF với loop
                    imageio.mimsave(
                        self.filename,
                        self.frames,
                        fps=self.fps,
                        loop=0  # Loop vô hạn
                    )
                else:
                    # Video format khác
                    imageio.mimsave(
                        self.filename,
                        self.frames,
                        fps=self.fps
                    )
                print(f"✅ Video đã lưu: {self.filename} ({len(self.frames)} frames)")
        
        elif self.backend == 'pillow':
            if len(self.frames) > 0:
                # Pillow chỉ hỗ trợ GIF
                pil_images = [Image.fromarray(frame) for frame in self.frames]
                duration = int(1000 / self.fps)  # milliseconds
                
                pil_images[0].save(
                    self.filename,
                    save_all=True,
                    append_images=pil_images[1:],
                    duration=duration,
                    loop=0
                )
                print(f"✅ GIF đã lưu: {self.filename} ({len(self.frames)} frames)")
    
    def __enter__(self):
        """Context manager support"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager support"""
        self.save()


def record_pygame_video(
    draw_function,
    filename: str,
    fps: int = 30,
    num_frames: int = 100,
    backend: str = 'auto',
    **draw_kwargs
) -> str:
    """
    Hàm tiện ích để ghi video từ một draw function.
    
    Args:
        draw_function: Function nhận surface làm tham số đầu tiên và vẽ lên đó
        filename: Tên file output
        fps: Frames per second
        num_frames: Số frames cần ghi
        backend: Video backend
        **draw_kwargs: Các tham số khác cho draw_function
    
    Returns:
        str: Đường dẫn đến file video đã lưu
    
    Example:
        def draw_circle(surface, frame_num):
            import pygame
            pygame.draw.circle(surface, (255, 0, 0), (frame_num * 5, 100), 20)
        
        record_pygame_video(
            draw_circle,
            "circle.mp4",
            fps=30,
            num_frames=100
        )
    """
    import pygame
    
    pygame.init()
    
    # Tạo surface (giả sử 800x600, có thể custom)
    surface = pygame.display.set_mode((800, 600))
    
    with VideoRecorder(filename, fps, backend) as recorder:
        for frame_num in range(num_frames):
            # Vẽ frame
            draw_function(surface, frame_num, **draw_kwargs)
            
            # Thêm vào recorder
            recorder.add_frame(surface)
            
            # Update display (optional)
            pygame.display.flip()
    
    pygame.quit()
    return os.path.abspath(filename)


# ==================== INTEGRATION VỚI VISUALIZE_LNS2.PY ====================

def create_lns2_video(
    grid,
    paths,
    agents_data,
    output_file: str = "lns2_animation.mp4",
    fps: int = 10,
    cell_size: Optional[int] = None,
    max_window_size: Tuple[int, int] = (1600, 900),
    backend: str = 'auto'
) -> str:
    """
    Tạo video từ LNS2 paths animation.
    
    Args:
        grid: Grid 2D của map
        paths: Paths từ LNS2
        agents_data: Danh sách agents
        output_file: Tên file output
        fps: Frames per second (khuyến nghị 5-15 cho animation rõ ràng)
        cell_size: Kích thước ô
        max_window_size: Kích thước cửa sổ tối đa
        backend: Video backend
    
    Returns:
        str: Đường dẫn file video
    
    Example:
        create_lns2_video(
            grid, paths, agents,
            output_file="demo.mp4",
            fps=10
        )
    """
    import pygame
    from datetime import datetime
    from tools.map_loader import COLORS_PYGAME, _calculate_optimal_cell_size
    from tools.map_loader_interactive import generate_agent_colors
    
    # Tạo folder result_record nếu chưa có
    result_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "result_record")
    os.makedirs(result_dir, exist_ok=True)
    
    # Tạo tên file unique: thêm timestamp nếu file đã tồn tại
    base_name = os.path.basename(output_file)
    name_part, ext = os.path.splitext(base_name)
    output_path = os.path.join(result_dir, base_name)
    
    # Kiểm tra nếu file đã tồn tại thì thêm timestamp
    if os.path.exists(output_path):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_name = f"{name_part}_{timestamp}{ext}"
        output_path = os.path.join(result_dir, base_name)
        print(f"  ⚠ File đã tồn tại, đổi tên thành: {base_name}")
    
    output_file = output_path
    
    height = len(grid)
    width = len(grid[0]) if height > 0 else 0
    
    # Tính cell_size
    if cell_size is None:
        cell_size = _calculate_optimal_cell_size(width, height, max_window_size[0], max_window_size[1])
        print(f"  📐 Cell size tự động: {cell_size}px (map: {width}x{height})")
    else:
        print(f"  📐 Cell size: {cell_size}px (được chỉ định)")
    
    # Tạo màu cho agents
    agent_colors = generate_agent_colors(len(agents_data), 'auto')
    
    # Khởi tạo pygame
    pygame.init()
    screen_width = width * cell_size
    screen_height = height * cell_size
    screen = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption(f"Recording LNS2 Animation - {len(agents_data)} agents")
    
    # Tìm makespan
    makespan = max(len(path) for path in paths) if paths else 1
    
    print(f"\n📹 Đang ghi video...")
    print(f"  - Output: {output_file}")
    print(f"  - FPS: {fps}")
    print(f"  - Total frames: {makespan}")
    print(f"  - Duration: ~{makespan/fps:.1f}s")
    
    with VideoRecorder(output_file, fps, backend) as recorder:
        for timestep in range(makespan):
            # Xóa màn hình với màu trắng (background)
            screen.fill((255, 255, 255))
            
            # Vẽ map - giữ nguyên màu gốc cho từng loại terrain (pixel art style)
            for y in range(height):
                for x in range(width):
                    cell = grid[y][x]
                    color = COLORS_PYGAME.get(cell, (200, 200, 200))  # Default = xám nhạt
                    # Vẽ ô với padding 1px để tạo grid line mỏng
                    rect = pygame.Rect(x * cell_size + 1, y * cell_size + 1, cell_size - 1, cell_size - 1)
                    pygame.draw.rect(screen, color, rect)
            
            # Vẽ agents tại timestep hiện tại
            for agent_idx, path in enumerate(paths):
                # Lấy vị trí hiện tại: nếu path đã hết thì giữ nguyên vị trí cuối
                if timestep < len(path):
                    row, col = path[timestep]
                else:
                    # Agent đã đến đích, giữ ở vị trí cuối cùng
                    row, col = path[-1]
                
                # Vẽ goal (HOLLOW circle - chỉ viền dày, pixel art style)
                goal_row, goal_col = agents_data[agent_idx]['goal'][1], agents_data[agent_idx]['goal'][0]
                goal_center_x = goal_col * cell_size + cell_size // 2
                goal_center_y = goal_row * cell_size + cell_size // 2
                goal_color = agent_colors[agent_idx]  # Dùng màu agent
                goal_radius = max(int(cell_size * 0.8), 7)
                goal_border = max(3, cell_size // 4)  # Viền mảnh cho pixel art
                pygame.draw.circle(screen, goal_color, 
                                 (goal_center_x, goal_center_y), 
                                 goal_radius, goal_border)
                
                # Vẽ agent (SOLID circle - đầy màu với viền đen mảnh, pixel art style)
                center_x = col * cell_size + cell_size // 2
                center_y = row * cell_size + cell_size // 2
                radius = max(int(cell_size * 0.9), 8)
                border = max(2, cell_size // 4)  # Viền đen mảnh cho pixel art
                
                # Vẽ vòng tròn đầy màu trước
                pygame.draw.circle(screen, agent_colors[agent_idx], (center_x, center_y), radius)
                # Vẽ viền đen DÀY để nổi bật (pixel art style)
                pygame.draw.circle(screen, (0, 0, 0), (center_x, center_y), radius, border)
                
                # Vẽ agent ID (số trắng, nhỏ, cùng cỡ radius, pixel art style)
                font_size = max(16, int(radius * 0.6))  # Font nhỏ hơn, dựa trên radius
                font = pygame.font.Font(None, font_size)
                # Thêm shadow đen cho text để rõ hơn
                text_shadow = font.render(str(agent_idx), True, (0, 0, 0))
                text = font.render(str(agent_idx), True, (255, 255, 255))
                text_rect = text.get_rect(center=(center_x, center_y))
                # Vẽ shadow trước (offset nhỏ hơn)
                screen.blit(text_shadow, (text_rect.x + 1, text_rect.y + 1))
                # Vẽ text chính
                screen.blit(text, text_rect)
            
            # Vẽ timestep info với background trắng (rõ ràng như hình bên trái)
            font = pygame.font.Font(None, 36)
            info_text = f"Timestep: {timestep}/{makespan-1} | Agents: {len(agents_data)}"
            text_surface = font.render(info_text, True, (0, 0, 0))
            # Tạo background trắng cho text
            text_bg = pygame.Surface((text_surface.get_width() + 10, text_surface.get_height() + 6))
            text_bg.fill((255, 255, 255))
            text_bg.set_alpha(230)  # Hơi trong suốt
            screen.blit(text_bg, (5, 5))
            screen.blit(text_surface, (10, 8))
            
            # Thêm frame vào video
            recorder.add_frame(screen)
            
            # Progress
            if (timestep + 1) % max(1, makespan // 10) == 0:
                print(f"  Progress: {timestep+1}/{makespan} frames ({(timestep+1)/makespan*100:.1f}%)")
    
    pygame.quit()
    
    print(f"\n✅ Video hoàn thành: {os.path.abspath(output_file)}")
    return os.path.abspath(output_file)


if __name__ == "__main__":
    # Test simple
    print("Testing VideoRecorder...")
    
    import pygame
    pygame.init()
    
    # Test 1: Tạo video đơn giản
    surface = pygame.display.set_mode((400, 300))
    
    with VideoRecorder("test_video.mp4", fps=30) as recorder:
        for i in range(100):
            surface.fill((i * 2, 100, 200))
            pygame.draw.circle(surface, (255, 255, 0), (200 + i, 150), 30)
            recorder.add_frame(surface)
    
    pygame.quit()
    print("✅ Test hoàn thành! Kiểm tra file test_video.mp4")