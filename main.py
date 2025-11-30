"""
VecChase - A filled vector version of the classic ZX Spectrum game Deathchase
A 3D motorcycle chase game with filled polygon graphics
"""

import pygame
import math
import random
from typing import List, Tuple
import numpy as np

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 200, 0)
DARK_GREEN = (0, 100, 0)
BROWN = (139, 69, 19)
RED = (255, 0, 0)
BLUE = (0, 100, 255)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
YELLOW = (255, 255, 0)

# Game constants
PLAYER_SPEED = 0.3
ENEMY_SPEED = 0.15
ROAD_WIDTH = 4.0
VIEW_DISTANCE = 50.0
HORIZON_Y = SCREEN_HEIGHT // 2

class Vector3D:
    """3D vector class for 3D calculations"""
    def __init__(self, x: float, y: float, z: float):
        self.x = x
        self.y = y
        self.z = z
    
    def __add__(self, other):
        return Vector3D(self.x + other.x, self.y + other.y, self.z + other.z)
    
    def __sub__(self, other):
        return Vector3D(self.x - other.x, self.y - other.y, self.z - other.z)
    
    def __mul__(self, scalar: float):
        return Vector3D(self.x * scalar, self.y * scalar, self.z * scalar)
    
    def dot(self, other):
        return self.x * other.x + self.y * other.y + self.z * other.z
    
    def length(self):
        return math.sqrt(self.x**2 + self.y**2 + self.z**2)

class Polygon3D:
    """3D polygon for rendering"""
    def __init__(self, points: List[Vector3D], color: Tuple[int, int, int]):
        self.points = points
        self.color = color
        self.center = self._calculate_center()
    
    def _calculate_center(self):
        """Calculate the center point of the polygon"""
        if not self.points:
            return Vector3D(0, 0, 0)
        sum_x = sum(p.x for p in self.points)
        sum_y = sum(p.y for p in self.points)
        sum_z = sum(p.z for p in self.points)
        n = len(self.points)
        return Vector3D(sum_x / n, sum_y / n, sum_z / n)
    
    def get_depth(self):
        """Get the average Z depth for sorting"""
        return self.center.z

class Renderer3D:
    """3D renderer with filled polygon support"""
    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.camera_pos = Vector3D(0, 0, 0)
        self.camera_angle = 0.0
    
    def project_point(self, point: Vector3D) -> Tuple[int, int]:
        """Project a 3D point to 2D screen coordinates"""
        # Perspective projection
        if point.z <= 0:
            return None, None
        
        # Scale based on distance
        scale = 1.0 / (point.z + 1.0)
        
        # Project to screen
        x = int(SCREEN_WIDTH // 2 + point.x * scale * 200)
        y = int(HORIZON_Y - point.y * scale * 200)
        
        return x, y
    
    def project_polygon(self, polygon: Polygon3D) -> List[Tuple[int, int]]:
        """Project all points of a polygon to 2D"""
        projected = []
        for point in polygon.points:
            x, y = self.project_point(point)
            if x is not None and y is not None:
                projected.append((x, y))
        return projected if len(projected) == len(polygon.points) else None
    
    def render_polygon(self, polygon: Polygon3D):
        """Render a filled polygon"""
        projected = self.project_polygon(polygon)
        if projected and len(projected) >= 3:
            # Calculate lighting based on depth
            depth = polygon.get_depth()
            brightness = max(0.3, min(1.0, 1.0 - depth / VIEW_DISTANCE))
            color = tuple(int(c * brightness) for c in polygon.color)
            
            # Draw filled polygon
            pygame.draw.polygon(self.screen, color, projected)
            # Draw outline for definition
            pygame.draw.polygon(self.screen, tuple(max(0, c - 30) for c in color), projected, 1)

class Tree:
    """Tree object in the 3D world"""
    def __init__(self, x: float, z: float):
        self.x = x
        self.z = z
        self.width = 0.5
        self.height = 2.0
    
    def get_polygons(self) -> List[Polygon3D]:
        """Get the polygons that make up this tree"""
        polygons = []
        
        # Tree trunk (brown)
        trunk_points = [
            Vector3D(self.x - self.width/2, 0, self.z),
            Vector3D(self.x + self.width/2, 0, self.z),
            Vector3D(self.x + self.width/2, self.height * 0.3, self.z),
            Vector3D(self.x - self.width/2, self.height * 0.3, self.z),
        ]
        polygons.append(Polygon3D(trunk_points, BROWN))
        
        # Tree foliage (green, multiple layers for filled look)
        foliage_layers = 3
        for i in range(foliage_layers):
            layer_height = self.height * 0.3 + i * self.height * 0.25
            layer_width = self.width * (1.5 - i * 0.2)
            foliage_points = [
                Vector3D(self.x - layer_width/2, layer_height, self.z),
                Vector3D(self.x + layer_width/2, layer_height, self.z),
                Vector3D(self.x + layer_width/2 * 0.7, layer_height + self.height * 0.25, self.z),
                Vector3D(self.x - layer_width/2 * 0.7, layer_height + self.height * 0.25, self.z),
            ]
            # Vary green color slightly
            green_shade = tuple(max(0, min(255, c + random.randint(-20, 20))) for c in DARK_GREEN)
            polygons.append(Polygon3D(foliage_points, green_shade))
        
        return polygons

class Motorcycle:
    """Motorcycle object (player or enemy)"""
    def __init__(self, x: float, z: float, is_enemy: bool = False):
        self.x = x
        self.z = z
        self.is_enemy = is_enemy
        self.width = 0.8
        self.length = 1.2
        self.height = 0.6
        self.speed = ENEMY_SPEED if is_enemy else PLAYER_SPEED
    
    def get_polygons(self) -> List[Polygon3D]:
        """Get the polygons that make up this motorcycle"""
        polygons = []
        color = RED if self.is_enemy else BLUE
        
        # Main body (rectangular)
        body_points = [
            Vector3D(self.x - self.width/2, self.height, self.z),
            Vector3D(self.x + self.width/2, self.height, self.z),
            Vector3D(self.x + self.width/2, self.height + self.length * 0.3, self.z),
            Vector3D(self.x - self.width/2, self.height + self.length * 0.3, self.z),
        ]
        polygons.append(Polygon3D(body_points, color))
        
        # Front wheel
        wheel_radius = 0.3
        wheel_points = []
        for angle in range(0, 360, 30):
            rad = math.radians(angle)
            wheel_points.append(Vector3D(
                self.x + wheel_radius * math.cos(rad),
                self.height + self.length * 0.1,
                self.z + wheel_radius * math.sin(rad)
            ))
        polygons.append(Polygon3D(wheel_points, DARK_GRAY))
        
        # Back wheel
        wheel_points2 = []
        for angle in range(0, 360, 30):
            rad = math.radians(angle)
            wheel_points2.append(Vector3D(
                self.x + wheel_radius * math.cos(rad),
                self.height + self.length * 0.9,
                self.z + wheel_radius * math.sin(rad)
            ))
        polygons.append(Polygon3D(wheel_points2, DARK_GRAY))
        
        # Rider (simple representation)
        rider_points = [
            Vector3D(self.x - self.width/3, self.height + self.length * 0.3, self.z),
            Vector3D(self.x + self.width/3, self.height + self.length * 0.3, self.z),
            Vector3D(self.x + self.width/4, self.height + self.length * 0.7, self.z),
            Vector3D(self.x - self.width/4, self.height + self.length * 0.7, self.z),
        ]
        polygons.append(Polygon3D(rider_points, GRAY))
        
        return polygons
    
    def update(self, player_x: float = 0):
        """Update motorcycle position"""
        if self.is_enemy:
            # Enemies move forward (toward player)
            self.z -= self.speed
            # Slight random movement
            self.x += random.uniform(-0.05, 0.05)
        else:
            # Player movement is handled separately
            pass

class Bullet:
    """Bullet/projectile"""
    def __init__(self, x: float, z: float):
        self.x = x
        self.z = z
        self.speed = 0.5
        self.radius = 0.1
    
    def update(self):
        """Update bullet position"""
        self.z -= self.speed
    
    def get_polygon(self) -> Polygon3D:
        """Get the polygon for the bullet"""
        points = []
        for angle in range(0, 360, 20):
            rad = math.radians(angle)
            points.append(Vector3D(
                self.x + self.radius * math.cos(rad),
                0.3,
                self.z + self.radius * math.sin(rad)
            ))
        return Polygon3D(points, YELLOW)
    
    def is_off_screen(self) -> bool:
        """Check if bullet is off screen"""
        return self.z < 0 or self.z > VIEW_DISTANCE

class Game:
    """Main game class"""
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("VecChase - Deathchase Remake")
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.renderer = Renderer3D(self.screen)
        self.player = Motorcycle(0, 0, is_enemy=False)
        self.enemies: List[Motorcycle] = []
        self.trees: List[Tree] = []
        self.bullets: List[Bullet] = []
        
        self.score = 0
        self.game_over = False
        
        # Initialize trees
        self._generate_trees()
        
        # Initialize enemies
        self._spawn_enemy()
        
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
    
    def _generate_trees(self):
        """Generate trees in the forest"""
        for _ in range(100):
            x = random.uniform(-ROAD_WIDTH * 2, ROAD_WIDTH * 2)
            z = random.uniform(5, VIEW_DISTANCE)
            self.trees.append(Tree(x, z))
    
    def _spawn_enemy(self):
        """Spawn a new enemy"""
        x = random.uniform(-ROAD_WIDTH, ROAD_WIDTH)
        z = VIEW_DISTANCE
        self.enemies.append(Motorcycle(x, z, is_enemy=True))
    
    def handle_input(self):
        """Handle player input"""
        keys = pygame.key.get_pressed()
        
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.player.x -= PLAYER_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.player.x += PLAYER_SPEED
        
        # Keep player on road
        self.player.x = max(-ROAD_WIDTH, min(ROAD_WIDTH, self.player.x))
    
    def handle_events(self):
        """Handle pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    # Shoot
                    self.bullets.append(Bullet(self.player.x, self.player.z))
                elif event.key == pygame.K_r and self.game_over:
                    # Restart game
                    self.__init__()
                elif event.key == pygame.K_ESCAPE:
                    self.running = False
    
    def update(self):
        """Update game state"""
        if self.game_over:
            return
        
        # Update enemies
        for enemy in self.enemies[:]:
            enemy.update()
            if enemy.z < -5:
                self.enemies.remove(enemy)
                self._spawn_enemy()
        
        # Update bullets
        for bullet in self.bullets[:]:
            bullet.update()
            if bullet.is_off_screen():
                self.bullets.remove(bullet)
                continue
            
            # Check collision with enemies
            for enemy in self.enemies[:]:
                distance = math.sqrt((bullet.x - enemy.x)**2 + (bullet.z - enemy.z)**2)
                if distance < 0.5:
                    self.enemies.remove(enemy)
                    self.bullets.remove(bullet)
                    self.score += 100
                    self._spawn_enemy()
                    break
        
        # Check collision with enemies
        for enemy in self.enemies:
            distance = math.sqrt((self.player.x - enemy.x)**2 + (self.player.z - enemy.z)**2)
            if distance < 0.8:
                self.game_over = True
        
        # Spawn new enemies periodically
        if len(self.enemies) < 3 and random.random() < 0.01:
            self._spawn_enemy()
    
    def render(self):
        """Render the game"""
        # Clear screen
        self.screen.fill(BLACK)
        
        # Draw sky gradient
        for y in range(HORIZON_Y):
            color_factor = y / HORIZON_Y
            color = (
                int(20 * color_factor),
                int(30 * color_factor),
                int(50 * color_factor)
            )
            pygame.draw.line(self.screen, color, (0, y), (SCREEN_WIDTH, y))
        
        # Draw ground
        pygame.draw.rect(self.screen, DARK_GREEN, (0, HORIZON_Y, SCREEN_WIDTH, SCREEN_HEIGHT - HORIZON_Y))
        
        # Collect all polygons
        all_polygons: List[Polygon3D] = []
        
        # Add trees
        for tree in self.trees:
            all_polygons.extend(tree.get_polygons())
        
        # Add enemies
        for enemy in self.enemies:
            all_polygons.extend(enemy.get_polygons())
        
        # Add player
        all_polygons.extend(self.player.get_polygons())
        
        # Add bullets
        for bullet in self.bullets:
            all_polygons.append(bullet.get_polygon())
        
        # Sort by depth (back to front)
        all_polygons.sort(key=lambda p: p.get_depth(), reverse=True)
        
        # Render all polygons
        for polygon in all_polygons:
            # Transform to camera space (player is at origin)
            transformed_points = []
            for point in polygon.points:
                # Translate relative to player
                transformed = Vector3D(
                    point.x - self.player.x,
                    point.y,
                    point.z - self.player.z
                )
                transformed_points.append(transformed)
            
            transformed_polygon = Polygon3D(transformed_points, polygon.color)
            self.renderer.render_polygon(transformed_polygon)
        
        # Draw road
        self._draw_road()
        
        # Draw UI
        self._draw_ui()
    
    def _draw_road(self):
        """Draw the road with perspective"""
        road_color = GRAY
        for i in range(20):
            z = i * 2.5
            if z > VIEW_DISTANCE:
                break
            
            scale = 1.0 / (z + 1.0)
            road_width = ROAD_WIDTH * scale * 200
            
            y = int(HORIZON_Y - z * scale * 200)
            if y < HORIZON_Y:
                pygame.draw.line(
                    self.screen,
                    road_color,
                    (SCREEN_WIDTH // 2 - int(road_width), y),
                    (SCREEN_WIDTH // 2 + int(road_width), y)
                )
        
        # Road center line
        for i in range(20):
            z = i * 2.5
            if z > VIEW_DISTANCE:
                break
            
            scale = 1.0 / (z + 1.0)
            y = int(HORIZON_Y - z * scale * 200)
            if y < HORIZON_Y and i % 2 == 0:
                pygame.draw.line(
                    self.screen,
                    YELLOW,
                    (SCREEN_WIDTH // 2 - 5, y),
                    (SCREEN_WIDTH // 2 + 5, y)
                )
    
    def _draw_ui(self):
        """Draw UI elements"""
        # Score
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        # Instructions
        if not self.game_over:
            instructions = [
                "A/Left Arrow: Move Left",
                "D/Right Arrow: Move Right",
                "Space: Shoot",
                "ESC: Quit"
            ]
            for i, instruction in enumerate(instructions):
                text = self.small_font.render(instruction, True, WHITE)
                self.screen.blit(text, (10, SCREEN_HEIGHT - 100 + i * 25))
        else:
            game_over_text = self.font.render("GAME OVER", True, RED)
            text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(game_over_text, text_rect)
            
            restart_text = self.small_font.render("Press R to Restart", True, WHITE)
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40))
            self.screen.blit(restart_text, restart_rect)
    
    def run(self):
        """Main game loop"""
        while self.running:
            self.handle_events()
            self.handle_input()
            self.update()
            self.render()
            
            pygame.display.flip()
            self.clock.tick(FPS)
        
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()

