import pygame
import random
import os
import math
import time

pygame.mixer.init()
pygame.init()

# Enhanced color palette
RED = (255, 34, 65)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (34, 255, 34)
BLUE = (34, 34, 255)
YELLOW = (255, 255, 34)
PURPLE = (255, 34, 255)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)
DARK_GREEN = (0, 100, 0)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (50, 50, 50)

# Game settings
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 600
GRID_SIZE = 20

game_window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("🐍 ENHANCED SNAKE GAME 🐍")
# Load and scale images
try:
    bg = pygame.image.load("images.jpeg")
    bg = pygame.transform.scale(bg, (WINDOW_WIDTH, WINDOW_HEIGHT)).convert_alpha()
except:
    bg = None

try:
    snake_bg = pygame.image.load("snake.jpeg")
    snake_bg = pygame.transform.scale(snake_bg, (WINDOW_WIDTH, WINDOW_HEIGHT)).convert_alpha()
except:
    snake_bg = None

try:
    game_over_bg = pygame.image.load("gameoversnake.jpg")
    game_over_bg = pygame.transform.scale(game_over_bg, (WINDOW_WIDTH, WINDOW_HEIGHT)).convert_alpha()
except:
    game_over_bg = None

# Fonts
title_font = pygame.font.SysFont("Arial", 48, bold=True)
font = pygame.font.SysFont("Arial", 32)
small_font = pygame.font.SysFont("Arial", 24)
score_font = pygame.font.SysFont("Arial", 28, bold=True)

# Animation variables
pulse_time = 0
fade_alpha = 0

def create_gradient_surface(width, height, start_color, end_color):
    """Create a gradient surface for backgrounds"""
    surface = pygame.Surface((width, height))
    for y in range(height):
        ratio = y / height
        r = int(start_color[0] * (1 - ratio) + end_color[0] * ratio)
        g = int(start_color[1] * (1 - ratio) + end_color[1] * ratio)
        b = int(start_color[2] * (1 - ratio) + end_color[2] * ratio)
        pygame.draw.line(surface, (r, g, b), (0, y), (width, y))
    return surface
def draw_snake_segment(game_window, color, x, y, size, is_head=False):
    """Draw an enhanced snake segment with gradient and animation"""
    if is_head:
        # Draw snake head with eyes
        pygame.draw.rect(game_window, color, [x, y, size, size], border_radius=8)
        pygame.draw.rect(game_window, DARK_GREEN, [x, y, size, size], 2, border_radius=8)
        
        # Draw eyes
        eye_size = size // 6
        pygame.draw.circle(game_window, BLACK, (x + size//4, y + size//4), eye_size)
        pygame.draw.circle(game_window, BLACK, (x + 3*size//4, y + size//4), eye_size)
        pygame.draw.circle(game_window, WHITE, (x + size//4 + 1, y + size//4 - 1), eye_size//2)
        pygame.draw.circle(game_window, WHITE, (x + 3*size//4 + 1, y + size//4 - 1), eye_size//2)
    else:
        # Draw body segment with gradient effect
        pygame.draw.rect(game_window, color, [x, y, size, size], border_radius=4)
        pygame.draw.rect(game_window, DARK_GREEN, [x, y, size, size], 1, border_radius=4)

def draw_animated_snake(game_window, snake_list, segment_size):
    """Draw the entire snake with animation"""
    global pulse_time
    pulse_time += 0.1
    
    for i, segment in enumerate(snake_list):
        x, y = segment
        if i == len(snake_list) - 1:  # Head
            # Pulsing effect for head
            pulse_offset = int(math.sin(pulse_time) * 2)
            color = (min(255, GREEN[0] + pulse_offset), GREEN[1], GREEN[2])
            draw_snake_segment(game_window, color, x, y, segment_size, is_head=True)
        else:  # Body
            # Gradient effect for body
            intensity = 255 - (len(snake_list) - i - 1) * 10
            intensity = max(100, min(255, intensity))
            color = (0, intensity, 0)
            draw_snake_segment(game_window, color, x, y, segment_size)

def draw_animated_food(game_window, x, y):
    """Draw animated food with pulsing effect"""
    global pulse_time
    pulse_size = int(8 + math.sin(pulse_time * 2) * 2)
    
    # Draw outer glow
    for i in range(3):
        alpha = 100 - i * 30
        glow_size = pulse_size + i * 3
        s = pygame.Surface((glow_size * 2, glow_size * 2))
        s.set_alpha(alpha)
        pygame.draw.circle(s, YELLOW, (glow_size, glow_size), glow_size)
        game_window.blit(s, (x - glow_size, y - glow_size))
    
    # Draw main food
    pygame.draw.circle(game_window, RED, [x, y], pulse_size)
    pygame.draw.circle(game_window, YELLOW, [x, y], pulse_size - 2)
    pygame.draw.circle(game_window, RED, [x, y], pulse_size - 4)

def draw_text_with_shadow(surface, text, font, color, x, y, shadow_color=BLACK):
    """Draw text with shadow effect"""
    # Draw shadow
    shadow_text = font.render(text, True, shadow_color)
    surface.blit(shadow_text, (x + 2, y + 2))
    
    # Draw main text
    main_text = font.render(text, True, color)
    surface.blit(main_text, (x, y))

def draw_button(surface, text, x, y, width, height, color, text_color, hover=False):
    """Draw an animated button"""
    button_color = color
    if hover:
        button_color = tuple(min(255, c + 30) for c in color)
    
    pygame.draw.rect(surface, button_color, (x, y, width, height), border_radius=10)
    pygame.draw.rect(surface, WHITE, (x, y, width, height), 3, border_radius=10)
    
    text_surface = font.render(text, True, text_color)
    text_rect = text_surface.get_rect(center=(x + width//2, y + height//2))
    surface.blit(text_surface, text_rect)
clock = pygame.time.Clock()

def welcome():
    """Enhanced welcome screen with animations"""
    global fade_alpha, pulse_time
    
    # Load welcome music
    try:
        pygame.mixer.music.load('mellow-reverse-opening-flyby-SBA-300420849-preview (1) (mp3cut.net).mp3')
        pygame.mixer.music.play(-1)
    except:
        pass
    
    fade_alpha = 0
    exit_game = False
    
    # Create gradient background
    gradient_bg = create_gradient_surface(WINDOW_WIDTH, WINDOW_HEIGHT, (20, 50, 80), (80, 20, 50))
    
    while not exit_game:
        pulse_time += 0.05
        fade_alpha = min(255, fade_alpha + 3)
        
        for events in pygame.event.get():
            if events.type == pygame.QUIT:
                exit_game = True
            if events.type == pygame.KEYDOWN:
                if events.key == pygame.K_SPACE:
                    try:
                        pygame.mixer.music.load('music.mp3')
                        pygame.mixer.music.play(-1)
                    except:
                        pass
                    game_loop()
                    return
        
        # Draw background
        if snake_bg:
            game_window.blit(snake_bg, (0, 0))
        else:
            game_window.blit(gradient_bg, (0, 0))
        
        # Add fade-in effect
        fade_surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        fade_surface.set_alpha(255 - fade_alpha)
        fade_surface.fill(BLACK)
        game_window.blit(fade_surface, (0, 0))
        
        # Animated title
        title_y = 200 + int(math.sin(pulse_time) * 10)
        draw_text_with_shadow(game_window, "🐍 SNAKE GAME 🐍", title_font, YELLOW, 300, title_y)
        
        # Pulsing play instruction
        play_alpha = int(128 + 127 * math.sin(pulse_time * 2))
        play_color = (*CYAN[:2], play_alpha)
        play_surface = font.render("PRESS SPACE TO PLAY", True, play_color)
        game_window.blit(play_surface, (400, 350))
        
        # Animated snake preview
        preview_x = 100 + int(math.sin(pulse_time * 0.5) * 50)
        for i in range(5):
            segment_color = (0, 255 - i * 30, 0)
            draw_snake_segment(game_window, segment_color, preview_x + i * 25, 400, 20, i == 4)
        
        pygame.display.update()
        clock.tick(60)

def game_loop():
    """Enhanced game loop with animations and better gameplay"""
    snake_list = []
    snake_length = 1
    exit_game = False
    quit_game = False
    
    # Snake position (centered)
    x = WINDOW_WIDTH // 2
    y = WINDOW_HEIGHT // 2
    
    score = 0
    segment_size = GRID_SIZE
    
    # Food position
    f_x = random.randint(GRID_SIZE, WINDOW_WIDTH - GRID_SIZE)
    f_y = random.randint(GRID_SIZE, WINDOW_HEIGHT - GRID_SIZE)
    
    # Velocity
    vel_x = 0
    vel_y = 0
    speed = GRID_SIZE
    fps = 15
    
    # Game state
    paused = False
    
    # Load high score
    if not os.path.exists("high.txt"):
        with open("high.txt", "w") as f:
            f.write("0")
    
    with open("high.txt", "r") as f:
        highscore = int(f.read())
    
    # Create game background
    game_bg = create_gradient_surface(WINDOW_WIDTH, WINDOW_HEIGHT, (10, 30, 10), (30, 60, 30))
   while not exit_game:
    
      if quit_game:
         with open("high.txt","w") as f:
            f.write(str(highscore))
         game_window.fill((255,255,255))
         game_window.blit(g,(0,0))
         func("GAME OVER!! PRESS ENTER TO CONTINUE",(11, 157, 214),400,230)
         for events in pygame.event.get():
            if (events.type==pygame.QUIT):
               exit_game=True
            if events.type==pygame.KEYDOWN :
               if events.key==pygame.K_RETURN:
                  welvome()
      else:
         for events in pygame.event.get():
            if (events.type==pygame.QUIT):
               exit_game=True
            if events.type==pygame.KEYDOWN :
               if events.key==pygame.K_RIGHT:
                  vel_x=init
                  vel_y=0
               elif events.key==pygame.K_LEFT:
                  vel_x=-init
                  vel_y=0
               elif events.key==pygame.K_UP:
                  vel_y=-init
                  vel_x=0
               elif events.key==pygame.K_DOWN:
                  vel_y=init
                  vel_x=0
               elif events.key==pygame.K_q:
                  score+=5
         x=x+vel_x
         y=y+vel_y
         if(abs(x-f_x)<10 and abs(y-f_y)<10):
           
            score+=10
            if score> int(highscore):
               highscore=score
            f_x=random.randint(20,600)
            f_y=random.randint(20,250)
            init=init+1
            snake_length+=3
         head=[]
         head.append(x)
         head.append(y)
         snake_list.append(head)
         if len(snake_list)>snake_length:
            del snake_list[0]
         if head in snake_list[:-1]:
            pygame.mixer.music.load('mixkit-arcade-retro-run-sound-220.wav')
            pygame.mixer.music.play()
            
            quit_game=True
         if x<0 or x>1200 or y<0 or y>500:
            pygame.mixer.music.load('mixkit-arcade-retro-run-sound-220.wav')
            pygame.mixer.music.play()
            quit_game=True
         
         game_window.fill((255,255,255))
         game_window.blit(bg,(0,0))
         poly(game_window,n,snake_list,p,q)
         func("SCORE: "+str(score)+"        HIGH SCORE :"+str(highscore),a,5,5)
         pygame.draw.circle(game_window,a,[f_x,f_y],8,8)
      clock.tick(fps)
      pygame.display.update()   
welvome()