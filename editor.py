import pygame

class Editor:
    def __init__(self, grid):
        # Deep copy of grid
        self.grid = [row[:] for row in grid]
        self.rows = len(self.grid)
        self.cols = len(self.grid[0]) if self.grid else 0
        self.current_tile = 1
        self.dragging = False
        self.tile_size = 16
        self.palette_x = self.cols * self.tile_size + 20
        self.palette_y = 20
        self.drag_start = None
        self.drag_end = None
        self.clipboard = None

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mods = pygame.key.get_mods()
                if mods & pygame.KMOD_CTRL:
                    self.copy()
                else:
                    mx, my = event.pos
                    gx = mx // self.tile_size
                    gy = my // self.tile_size
                    if 0 <= gx < self.cols and 0 <= gy < self.rows:
                        self.drag_start = (gx, gy)
                        self.drag_end = (gx, gy)
                    self.dragging = True
        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                if self.drag_start and self.drag_end:
                    x1 = min(self.drag_start[0], self.drag_end[0])
                    y1 = min(self.drag_start[1], self.drag_end[1])
                    x2 = max(self.drag_start[0], self.drag_end[0])
                    y2 = max(self.drag_start[1], self.drag_end[1])
                    for yy in range(y1, y2+1):
                        for xx in range(x1, x2+1):
                            if 0 <= xx < self.cols and 0 <= yy < self.rows:
                                self.grid[yy][xx] = self.current_tile
                self.dragging = False
                self.drag_start = None
                self.drag_end = None
        if event.type == pygame.MOUSEMOTION:
            if self.dragging:
                mx, my = event.pos
                gx = mx // self.tile_size
                gy = my // self.tile_size
                if 0 <= gx < self.cols and 0 <= gy < self.rows:
                    self.grid[gy][gx] = self.current_tile
        if event.type == pygame.KEYDOWN:
            if event.key >= pygame.K_0 and event.key <= pygame.K_6:
                self.current_tile = event.key - pygame.K_0
            if event.key == pygame.K_s:
                self.save_map()
            if event.key == pygame.K_l:
                self.load_map()
            if event.key == pygame.K_i:
                self.import_map()
            if event.key == pygame.K_o:
                self.export_map()
            # Copy/Paste with Ctrl-C / Ctrl-V
            if event.key == pygame.K_c and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                self.copy()
            if event.key == pygame.K_v and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                self.paste()

    def render(self, screen):
        # Draw the map as a simple 2D grid in the top-left
        tile = self.tile_size
        for y in range(self.rows):
            for x in range(self.cols):
                v = self.grid[y][x]
                color = (40, 40, 40) if v == 0 else (140, 140, 200)
                pygame.draw.rect(screen, color, pygame.Rect(x * tile, y * tile, tile - 1, tile - 1))
        # Draw a simple tile palette on the right edge
        palette_base_x = self.cols * tile + 10
        font = pygame.font.SysFont(None, 18)
        for i in range(7):
            color = (60, 60, 60) if i == 0 else (120, 120, 200)
            pygame.draw.rect(screen, color, pygame.Rect(palette_base_x, i * tile + 10, tile - 4, tile - 4))
            lab = font.render(str(i), True, (255, 255, 255))
            screen.blit(lab, (palette_base_x + 4, i * tile + 12))
        # Drag-rectangle overlay
        if self.drag_start and self.drag_end:
            x1 = min(self.drag_start[0], self.drag_end[0]); y1 = min(self.drag_start[1], self.drag_end[1])
            x2 = max(self.drag_start[0], self.drag_end[0]); y2 = max(self.drag_start[1], self.drag_end[1])
            pygame.draw.rect(screen, (0, 255, 0), pygame.Rect(x1*tile, y1*tile, (x2-x1+1)*tile, (y2-y1+1)*tile), 2)

    def copy(self):
        self.clipboard = [row[:] for row in self.grid]

    def paste(self):
        if not hasattr(self, 'clipboard') or self.clipboard is None:
            return
        # Paste at top-left by default
        for y, row in enumerate(self.clipboard):
            for x, val in enumerate(row):
                if y < self.rows and x < self.cols:
                    self.grid[y][x] = val

    def import_map(self, path="doom_map.txt"):
        try:
            with open(path, 'r') as f:
                lines = [ln.strip() for ln in f if ln.strip()]
            self.grid = [[int(ch) for ch in line] for line in lines]
            self.rows = len(self.grid)
            self.cols = len(self.grid[0]) if self.grid else 0
        except Exception:
            pass

    def export_map(self, path="doom_map.txt"):
        with open(path, 'w') as f:
            for row in self.grid:
                f.write(''.join(str(v) for v in row) + '\n')


    def save_map(self, path="doom_map.txt"):
        with open(path, 'w') as f:
            for row in self.grid:
                f.write(''.join(str(v) for v in row) + "\n")

    def load_map(self, path="doom_map.txt"):
        try:
            with open(path, 'r') as f:
                lines = [ln.strip() for ln in f if ln.strip()]
            self.grid = [[int(ch) for ch in line] for line in lines]
            self.rows = len(self.grid)
            self.cols = len(self.grid[0]) if self.grid else 0
        except Exception:
            pass
