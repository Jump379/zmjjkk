import pygame
import sys

pygame.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
GRAY = (128, 128, 128)
YELLOW = (255, 255, 0)
BLUE = (0, 0, 255)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("坦克大战")
clock = pygame.time.Clock()

font = pygame.font.Font(None, 74)
small_font = pygame.font.Font(None, 36)

TANK_SIZE = 50
BULLET_SIZE = 10
BULLET_SPEED = 10
TANK_SPEED = 5
PLAYER_HP = 3
ENEMY_HP = 1

class Tank:
    def __init__(self, x, y, color, hp):
        self.x = x
        self.y = y
        self.color = color
        self.hp = hp
        self.direction = "UP"
        self.last_shot_time = 0
        self.width = TANK_SIZE
        self.height = TANK_SIZE
    
    def move(self, dx, dy, walls, tanks):
        new_x = self.x + dx
        new_y = self.y + dy
        
        if 0 <= new_x <= SCREEN_WIDTH - self.width and 0 <= new_y <= SCREEN_HEIGHT - self.height:
            temp_rect = pygame.Rect(new_x, new_y, self.width, self.height)
            collision = False
            
            for wall in walls:
                if temp_rect.colliderect(wall.rect):
                    collision = True
                    break
            
            if not collision:
                for tank in tanks:
                    if tank != self and temp_rect.colliderect(pygame.Rect(tank.x, tank.y, tank.width, tank.height)):
                        collision = True
                        break
            
            if not collision:
                self.x = new_x
                self.y = new_y
    
    def draw(self):
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
        
        if self.direction == "UP":
            pygame.draw.rect(screen, BLUE, (self.x + self.width//2 - 5, self.y - 10, 10, 20))
        elif self.direction == "DOWN":
            pygame.draw.rect(screen, BLUE, (self.x + self.width//2 - 5, self.y + self.height - 10, 10, 20))
        elif self.direction == "LEFT":
            pygame.draw.rect(screen, BLUE, (self.x - 10, self.y + self.height//2 - 5, 20, 10))
        elif self.direction == "RIGHT":
            pygame.draw.rect(screen, BLUE, (self.x + self.width - 10, self.y + self.height//2 - 5, 20, 10))
    
    def can_shoot(self, cooldown):
        current_time = pygame.time.get_ticks()
        if current_time - self.last_shot_time > cooldown:
            self.last_shot_time = current_time
            return True
        return False

class Bullet:
    def __init__(self, x, y, direction, is_player):
        self.x = x
        self.y = y
        self.direction = direction
        self.is_player = is_player
        self.size = BULLET_SIZE
        self.speed = BULLET_SPEED
        self.active = True
    
    def move(self):
        if self.direction == "UP":
            self.y -= self.speed
        elif self.direction == "DOWN":
            self.y += self.speed
        elif self.direction == "LEFT":
            self.x -= self.speed
        elif self.direction == "RIGHT":
            self.x += self.speed
        
        if self.x < 0 or self.x > SCREEN_WIDTH or self.y < 0 or self.y > SCREEN_HEIGHT:
            self.active = False
    
    def draw(self):
        pygame.draw.circle(screen, WHITE if self.is_player else RED, 
                          (int(self.x + self.size//2), int(self.y + self.size//2)), self.size//2)
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.size, self.size)

class Wall:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.rect = pygame.Rect(x, y, width, height)
    
    def draw(self):
        pygame.draw.rect(screen, GRAY, self.rect)

class Base:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 60
        self.height = 60
        self.rect = pygame.Rect(x, y, self.width, self.height)
        self.alive = True
    
    def draw(self):
        if self.alive:
            pygame.draw.rect(screen, YELLOW, self.rect)

class EnemyTank(Tank):
    def __init__(self, x, y):
        super().__init__(x, y, RED, ENEMY_HP)
        self.direction = "DOWN"
        self.last_dir_change = pygame.time.get_ticks()
        self.last_shot = pygame.time.get_ticks()
        self.move_axis = "x"
    
    def update(self, walls, tanks):
        current_time = pygame.time.get_ticks()
        
        if current_time - self.last_dir_change > 1000:
            if self.move_axis == "x":
                self.direction = "LEFT" if self.direction == "RIGHT" else "RIGHT"
            else:
                self.direction = "UP" if self.direction == "DOWN" else "DOWN"
            self.last_dir_change = current_time
        
        if self.direction == "UP":
            self.move(0, -TANK_SPEED, walls, tanks)
        elif self.direction == "DOWN":
            self.move(0, TANK_SPEED, walls, tanks)
        elif self.direction == "LEFT":
            self.move(-TANK_SPEED, 0, walls, tanks)
        elif self.direction == "RIGHT":
            self.move(TANK_SPEED, 0, walls, tanks)
        
        if current_time - self.last_shot > 2000:
            self.last_shot = current_time
            return True
        return False

def create_walls():
    walls = []
    wall_thickness = 20
    
    walls.append(Wall(0, 0, SCREEN_WIDTH, wall_thickness))
    walls.append(Wall(0, SCREEN_HEIGHT - wall_thickness, SCREEN_WIDTH, wall_thickness))
    walls.append(Wall(0, 0, wall_thickness, SCREEN_HEIGHT))
    walls.append(Wall(SCREEN_WIDTH - wall_thickness, 0, wall_thickness, SCREEN_HEIGHT))
    
    walls.append(Wall(250, 150, 100, 100))
    walls.append(Wall(450, 350, 100, 100))
    
    return walls

def reset_game():
    walls = create_walls()
    player = Tank(SCREEN_WIDTH//2 - TANK_SIZE//2, SCREEN_HEIGHT - 100, GREEN, PLAYER_HP)
    enemies = [
        EnemyTank(100, 100),
        EnemyTank(SCREEN_WIDTH//2 - TANK_SIZE//2, 100),
        EnemyTank(SCREEN_WIDTH - 150, 100)
    ]
    enemies[0].move_axis = "x"
    enemies[0].direction = "RIGHT"
    enemies[1].move_axis = "y"
    enemies[1].direction = "DOWN"
    enemies[2].move_axis = "x"
    enemies[2].direction = "LEFT"
    
    base = Base(SCREEN_WIDTH//2 - 30, SCREEN_HEIGHT - 80)
    bullets = []
    
    return walls, player, enemies, base, bullets

def draw_hp(player):
    hp_text = small_font.render(f"HP: {player.hp}", True, WHITE)
    screen.blit(hp_text, (10, 10))
    
    enemies_text = small_font.render(f"Enemies: {len(enemies)}", True, WHITE)
    screen.blit(enemies_text, (SCREEN_WIDTH - 120, 10))

walls, player, enemies, base, bullets = reset_game()
game_over = False
game_win = False

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.KEYDOWN:
            if game_over or game_win:
                if event.key == pygame.K_r:
                    walls, player, enemies, base, bullets = reset_game()
                    game_over = False
                    game_win = False
                elif event.key == pygame.K_q:
                    running = False
    
    if not game_over and not game_win:
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP]:
            player.direction = "UP"
            player.move(0, -TANK_SPEED, walls, [player] + enemies)
        if keys[pygame.K_DOWN]:
            player.direction = "DOWN"
            player.move(0, TANK_SPEED, walls, [player] + enemies)
        if keys[pygame.K_LEFT]:
            player.direction = "LEFT"
            player.move(-TANK_SPEED, 0, walls, [player] + enemies)
        if keys[pygame.K_RIGHT]:
            player.direction = "RIGHT"
            player.move(TANK_SPEED, 0, walls, [player] + enemies)
        
        if keys[pygame.K_SPACE]:
            if player.can_shoot(500):
                if player.direction == "UP":
                    bullets.append(Bullet(player.x + player.width//2 - BULLET_SIZE//2, player.y - BULLET_SIZE, "UP", True))
                elif player.direction == "DOWN":
                    bullets.append(Bullet(player.x + player.width//2 - BULLET_SIZE//2, player.y + player.height, "DOWN", True))
                elif player.direction == "LEFT":
                    bullets.append(Bullet(player.x - BULLET_SIZE, player.y + player.height//2 - BULLET_SIZE//2, "LEFT", True))
                elif player.direction == "RIGHT":
                    bullets.append(Bullet(player.x + player.width, player.y + player.height//2 - BULLET_SIZE//2, "RIGHT", True))
        
        for enemy in enemies[:]:
            should_shoot = enemy.update(walls, [player] + enemies)
            if should_shoot:
                if enemy.direction == "UP":
                    bullets.append(Bullet(enemy.x + enemy.width//2 - BULLET_SIZE//2, enemy.y - BULLET_SIZE, "UP", False))
                elif enemy.direction == "DOWN":
                    bullets.append(Bullet(enemy.x + enemy.width//2 - BULLET_SIZE//2, enemy.y + enemy.height, "DOWN", False))
                elif enemy.direction == "LEFT":
                    bullets.append(Bullet(enemy.x - BULLET_SIZE, enemy.y + enemy.height//2 - BULLET_SIZE//2, "LEFT", False))
                elif enemy.direction == "RIGHT":
                    bullets.append(Bullet(enemy.x + enemy.width, enemy.y + enemy.height//2 - BULLET_SIZE//2, "RIGHT", False))
        
        for bullet in bullets[:]:
            if bullet.active:
                bullet.move()
                bullet_rect = bullet.get_rect()
                
                for wall in walls:
                    if bullet_rect.colliderect(wall.rect):
                        bullet.active = False
                        break
                
                if bullet.active and base.alive and bullet_rect.colliderect(base.rect):
                    bullet.active = False
                    base.alive = False
                    game_over = True
                
                if bullet.active:
                    if bullet.is_player:
                        for enemy in enemies[:]:
                            if bullet_rect.colliderect(pygame.Rect(enemy.x, enemy.y, enemy.width, enemy.height)):
                                bullet.active = False
                                enemies.remove(enemy)
                                break
                    else:
                        if bullet_rect.colliderect(pygame.Rect(player.x, player.y, player.width, player.height)):
                            bullet.active = False
                            player.hp -= 1
                            if player.hp <= 0:
                                game_over = True
                
                for enemy in enemies[:]:
                    if base.alive and pygame.Rect(enemy.x, enemy.y, enemy.width, enemy.height).colliderect(base.rect):
                        base.alive = False
                        game_over = True
                        break
        
        bullets = [b for b in bullets if b.active]
        
        if len(enemies) == 0:
            game_win = True
        
        if player.hp <= 0 or not base.alive:
            game_over = True
    
    screen.fill(BLACK)
    
    for wall in walls:
        wall.draw()
    base.draw()
    player.draw()
    for enemy in enemies:
        enemy.draw()
    for bullet in bullets:
        bullet.draw()
    
    draw_hp(player)
    
    if game_over:
        game_over_text = font.render("GAME OVER", True, RED)
        restart_text = small_font.render("Press R to restart, Q to quit", True, WHITE)
        screen.blit(game_over_text, (SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2 - 50))
        screen.blit(restart_text, (SCREEN_WIDTH//2 - 180, SCREEN_HEIGHT//2 + 50))
    
    if game_win:
        win_text = font.render("YOU WIN!", True, GREEN)
        restart_text = small_font.render("Press R to restart, Q to quit", True, WHITE)
        screen.blit(win_text, (SCREEN_WIDTH//2 - 120, SCREEN_HEIGHT//2 - 50))
        screen.blit(restart_text, (SCREEN_WIDTH//2 - 180, SCREEN_HEIGHT//2 + 50))
    
    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()
