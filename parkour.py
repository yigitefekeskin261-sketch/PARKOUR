import pygame
import sys
import random
import time

# --- Oyun Ayarları ---
pygame.init()
info = pygame.display.Info()
SCREEN_WIDTH = info.current_w
SCREEN_HEIGHT = info.current_h
FPS = 60

# --- Renkler ---
WHITE = (255, 255, 255)
BLACK = (20, 20, 25)
BLUE_SKY = (135, 206, 235)
BROWN = (139, 69, 19)
RED = (255, 50, 50)
BLUE_GATE = (0, 100, 255)
YELLOW_GATE = (255, 255, 0)
ORANGE = (255, 165, 0) 
PINK = (255, 192, 203)
GOLD = (255, 215, 0)
NEON_BLUE = (0, 255, 255)
GRAY = (50, 50, 50)

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, speed_mult=1.0):
        super().__init__()
        self.image = pygame.Surface((30, 30))
        self.image.fill(RED)
        pygame.draw.rect(self.image, WHITE, (5, 5, 5, 5))
        pygame.draw.rect(self.image, WHITE, (20, 5, 5, 5))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.speed = 3 * speed_mult

    def update(self, player_rect):
        if self.rect.x < player_rect.x: self.rect.x += self.speed
        elif self.rect.x > player_rect.x: self.rect.x -= self.speed
        if self.rect.y < player_rect.y: self.rect.y += self.speed
        elif self.rect.y > player_rect.y: self.rect.y -= self.speed

class Star(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((20, 20), pygame.SRCALPHA)
        pygame.draw.circle(self.image, GOLD, (10, 10), 10)
        self.rect = self.image.get_rect(center=(x, y))

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.char_type = "kedi"
        self.update_appearance()
        self.rect = self.image.get_rect()
        self.reset_position()
        self.speed = 7
        self.jump_power = -22
        self.double_jump_power = -16
        self.vel_y = 0
        self.gravity = 0.9
        self.jump_count = 0
        self.space_was_pressed = False
        self.deaths = 0
        self.money = 0 
        self.total_score = 0 

    def update_appearance(self):
        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        p = 4
        if self.char_type == "kedi":
            pygame.draw.rect(self.image, ORANGE, (2*p, 0, p, p))
            pygame.draw.rect(self.image, ORANGE, (7*p, 0, p, p))
            pygame.draw.rect(self.image, ORANGE, (p, p, 8*p, 6*p))
            pygame.draw.rect(self.image, BLACK, (3*p, 3*p, p, p))
            pygame.draw.rect(self.image, BLACK, (6*p, 3*p, p, p))
            pygame.draw.rect(self.image, PINK, (4*p, 5*p, 2*p, p))
            pygame.draw.rect(self.image, ORANGE, (2*p, 7*p, 6*p, 3*p))
        else:
            D_BROWN = (101, 67, 33)
            pygame.draw.rect(self.image, D_BROWN, (p, p, 8*p, 7*p))
            pygame.draw.rect(self.image, BLACK, (0, p, 2*p, 4*p))
            pygame.draw.rect(self.image, BLACK, (8*p, p, 2*p, 4*p))
            pygame.draw.rect(self.image, WHITE, (3*p, 3*p, p, p))
            pygame.draw.rect(self.image, WHITE, (6*p, 3*p, p, p))
            pygame.draw.rect(self.image, BLACK, (4*p, 5*p, 2*p, p))

    def reset_position(self):
        self.rect.x = 100
        self.rect.y = SCREEN_HEIGHT - 200
        self.vel_y = 0
        self.jump_count = 0

    def update(self, platforms):
        keys = pygame.key.get_pressed()
        dx = 0
        if keys[pygame.K_a]: dx = -self.speed
        if keys[pygame.K_d]: dx = self.speed
        
        jump_key = keys[pygame.K_w] or keys[pygame.K_SPACE]
        if jump_key and not self.space_was_pressed:
            if self.jump_count == 0:
                self.vel_y = self.jump_power
                self.jump_count = 1
            elif self.jump_count == 1:
                self.vel_y = self.double_jump_power
                self.jump_count = 2
        self.space_was_pressed = jump_key

        self.vel_y += self.gravity
        self.rect.y += self.vel_y

        for plat in platforms:
            if self.rect.colliderect(plat.rect):
                if self.vel_y > 0:
                    self.rect.bottom = plat.rect.top
                    self.vel_y = 0
                    self.jump_count = 0
                elif self.vel_y < 0:
                    self.rect.top = plat.rect.bottom
                    self.vel_y = 0
        self.rect.x += dx
        if self.rect.left < 0: self.rect.left = 0

def build_level(level_num, is_stage=False, enemy_speed=1.0, enemies_enabled=True):
    sprites, plats, traps, gates, enemies, stars = pygame.sprite.Group(), pygame.sprite.Group(), pygame.sprite.Group(), pygame.sprite.Group(), pygame.sprite.Group(), pygame.sprite.Group()
    start = pygame.sprite.Sprite()
    start.image = pygame.Surface((400, 40)); start.image.fill(BROWN)
    start.rect = start.image.get_rect(x=0, y=SCREEN_HEIGHT-100)
    plats.add(start); sprites.add(start)
    
    last_x = 450
    level_length = 2500 + (level_num * 500)
    while last_x < level_length:
        h_pos = random.randint(SCREEN_HEIGHT-450, SCREEN_HEIGHT-150)
        w = random.randint(120, 220)
        p = pygame.sprite.Sprite()
        p.image = pygame.Surface((w, 30)); p.image.fill(BROWN)
        p.rect = p.image.get_rect(x=last_x, y=h_pos)
        plats.add(p); sprites.add(p)
        
        if random.random() < 0.3:
            st = Star(last_x + w//2, h_pos - 30)
            stars.add(st); sprites.add(st)

        if enemies_enabled and level_num >= 2:
            if random.random() < 0.1:
                en = Enemy(last_x, h_pos - 40, enemy_speed)
                enemies.add(en); sprites.add(en)
        if random.random() < 0.2:
            t = pygame.sprite.Sprite()
            t.image = pygame.Surface((20, 15)); t.image.fill(RED)
            t.rect = t.image.get_rect(x=last_x + 40, y=h_pos - 15)
            traps.add(t); sprites.add(t)
        last_x += w + random.randint(140, 280)
    
    gate = pygame.sprite.Sprite()
    gate.image = pygame.Surface((60, 400)); gate.image.fill(YELLOW_GATE if is_stage else BLUE_GATE)
    gate.rect = gate.image.get_rect(x=last_x + 100, y=SCREEN_HEIGHT-450)
    gates.add(gate); sprites.add(gate)
    return sprites, plats, traps, gates, enemies, stars

def get_player_name(screen, font):
    name = ""
    input_box = pygame.Rect(SCREEN_WIDTH//2 - 200, SCREEN_HEIGHT//2, 400, 50)
    while True:
        screen.fill(BLACK)
        title = font.render("Karakter Adını Yaz ve Enter'a Bas", True, NEON_BLUE)
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, SCREEN_HEIGHT//3))
        pygame.draw.rect(screen, NEON_BLUE, input_box, 2, border_radius=10)
        txt = font.render(name + "|", True, YELLOW_GATE)
        screen.blit(txt, (input_box.x + 10, input_box.y + 10))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and name.strip() != "": return name.strip()
                elif event.key == pygame.K_BACKSPACE: name = name[:-1]
                elif len(name) < 12 and event.unicode.isalnum(): name += event.unicode

def get_cheat_value(screen, font, prompt):
    val = ""
    while True:
        screen.fill(BLACK)
        txt = font.render(prompt + val + "_", True, GOLD)
        screen.blit(txt, (SCREEN_WIDTH//2 - txt.get_width()//2, SCREEN_HEIGHT//2))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN: return int(val) if val.isdigit() else 0
                elif event.key == pygame.K_BACKSPACE: val = val[:-1]
                elif event.unicode.isdigit(): val += event.unicode
            elif event.type == pygame.QUIT: return 0

# --- KAZANMA EKRANI GÜNCELLENDİ (OTOMATİK KAPANMAZ) ---
def draw_win_screen(screen, font, name, score, deaths, elapsed_time):
    running_win = True
    while running_win:
        screen.fill(BLACK)
        kupa_x, kupa_y = SCREEN_WIDTH//2, SCREEN_HEIGHT//3
        
        # Altın Kupa
        pygame.draw.rect(screen, GOLD, (kupa_x - 40, kupa_y, 80, 100)) 
        pygame.draw.circle(screen, GOLD, (kupa_x - 40, kupa_y + 30), 30, 5) 
        pygame.draw.circle(screen, GOLD, (kupa_x + 40, kupa_y + 30), 30, 5) 
        pygame.draw.rect(screen, GOLD, (kupa_x - 60, kupa_y + 100, 120, 20)) 
        
        mins = int(elapsed_time // 60)
        secs = int(elapsed_time % 60)
        time_str = f"{mins} dakika {secs} saniye"

        msg1 = font.render(f"Tebrikler {name}!", True, NEON_BLUE)
        msg2 = font.render("Bu kupayı kazandın!", True, YELLOW_GATE)
        
        stat_font = pygame.font.SysFont("Arial", 24, bold=True)
        s1 = stat_font.render(f"Toplam Skor: {score}", True, WHITE)
        s2 = stat_font.render(f"Toplam Ölüm: {deaths}", True, RED)
        s3 = stat_font.render(f"Bitirme Süresi: {time_str}", True, PINK)
        s4 = font.render("2. part yakında gelecek...", True, NEON_BLUE)
        s5 = stat_font.render("[ÇIKMAK İÇİN BİR TUŞA BAS]", True, WHITE)
        
        screen.blit(msg1, (SCREEN_WIDTH//2 - msg1.get_width()//2, 50))
        screen.blit(msg2, (SCREEN_WIDTH//2 - msg2.get_width()//2, 110))
        screen.blit(s1, (SCREEN_WIDTH//2 - s1.get_width()//2, kupa_y + 150))
        screen.blit(s2, (SCREEN_WIDTH//2 - s2.get_width()//2, kupa_y + 190))
        screen.blit(s3, (SCREEN_WIDTH//2 - s3.get_width()//2, kupa_y + 230))
        screen.blit(s4, (SCREEN_WIDTH//2 - s4.get_width()//2, kupa_y + 300))
        screen.blit(s5, (SCREEN_WIDTH//2 - s5.get_width()//2, SCREEN_HEIGHT - 50))
        
        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                running_win = False

def main():
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 28, bold=True)
    player_name = get_player_name(screen, font)
    
    start_time = time.time()
    
    current_level, current_stage = 1, 0
    paused, menu_active, music_on, enemies_on = False, False, True, True
    game_over = False
    diff_mult = 1.0

    player = Player()
    all_sprites, platforms, traps, gates, enemies, stars = build_level(current_level, enemies_enabled=enemies_on)
    all_sprites.add(player)

    while not game_over:
        mouse_pos = pygame.mouse.get_pos()
        mouse_clicked = False
        current_elapsed = time.time() - start_time
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN: mouse_clicked = True
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: paused = not paused; menu_active = False
                
                if menu_active:
                    if event.key == pygame.K_p:
                        ekstra = get_cheat_value(screen, font, "Ne kadar para istersin? ")
                        player.money += ekstra
                    
                    target = -1
                    if event.key == pygame.K_0: target = 10
                    elif pygame.K_1 <= event.key <= pygame.K_9: target = event.key - pygame.K_0
                    if target != -1:
                        current_level, current_stage = 5, target
                        all_sprites, platforms, traps, gates, enemies, stars = build_level(current_level, True, diff_mult, enemies_on)
                        player.reset_position(); all_sprites.add(player); menu_active = False; paused = False

        if not paused:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_k] and keys[pygame.K_o] and keys[pygame.K_d]: menu_active = True; paused = True

            player.update(platforms)
            enemies.update(player.rect)

            if player.rect.right > SCREEN_WIDTH / 2:
                diff = player.rect.right - SCREEN_WIDTH / 2
                player.rect.right = SCREEN_WIDTH / 2
                player.total_score += 1
                for s in all_sprites:
                    if s != player: s.rect.x -= diff

            hit_stars = pygame.sprite.spritecollide(player, stars, True)
            for s in hit_stars:
                player.money += 5
                player.total_score += 50 

            if pygame.sprite.spritecollideany(player, gates):
                if current_level < 4: current_level += 1
                elif current_level == 4: current_level = 5; current_stage = 1
                else:
                    if current_stage < 10: current_stage += 1
                    else:
                        draw_win_screen(screen, font, player_name, player.total_score, player.deaths, current_elapsed)
                        game_over = True
                
                if not game_over:
                    player.total_score += 500 
                    all_sprites, platforms, traps, gates, enemies, stars = build_level(current_level, current_level==5, diff_mult, enemies_on)
                    player.reset_position(); all_sprites.add(player)

            if pygame.sprite.spritecollideany(player, traps) or pygame.sprite.spritecollideany(player, enemies) or player.rect.top > SCREEN_HEIGHT:
                player.deaths += 1
                all_sprites, platforms, traps, gates, enemies, stars = build_level(current_level, current_level==5, diff_mult, enemies_on)
                player.reset_position(); all_sprites.add(player)

            screen.fill(BLUE_SKY)
            all_sprites.draw(screen)
            tag = f"Bölüm: {current_level}" if current_level <= 4 else f"Aşama: {current_stage}/10"
            
            # --- ÜST BİLGİ PANELİ (SÜRE EKLENDİ) ---
            mins = int(current_elapsed // 60)
            secs = int(current_elapsed % 60)
            time_text = f"SÜRE: {mins:02}:{secs:02}"
            
            info_text = font.render(f"{player_name} | {tag} | PARA: {player.money} | SKOR: {player.total_score} | ÖLÜM: {player.deaths}", True, WHITE)
            timer_surf = font.render(time_text, True, YELLOW_GATE)
            
            screen.blit(info_text, (20, 20))
            screen.blit(timer_surf, (SCREEN_WIDTH - 200, 20))
        
        else:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200))
            screen.blit(overlay, (0,0))
            
            if menu_active:
                txt = font.render("HİLE AKTİF! 0-9: Bölüm Seç | P: Para Hilesi", True, YELLOW_GATE)
                screen.blit(txt, (SCREEN_WIDTH//2 - txt.get_width()//2, 200))
            else:
                btns = [
                    ("DEVAM ET", 150),
                    (f"CANAVARLAR: {'AÇIK' if enemies_on else 'KAPALI'}", 220),
                    # Müzik seçeneği menüden kaldırıldı
                    ("--- MARKET (SÜPER GÜÇLER) ---", 360),
                    (f"HIZI ARTIR (50 PARA)", 410),
                    (f"ZIPLAMAYI ARTIR (100 PARA)", 480),
                    (f"YERÇEKİMİNİ AZALT (150 PARA)", 550),
                    ("ÇIKIŞ", 640)
                ]
                for text, y in btns:
                    rect = pygame.Rect(SCREEN_WIDTH//2 - 200, y, 400, 50)
                    if "---" not in text:
                        pygame.draw.rect(screen, GRAY, rect, border_radius=10)
                        if rect.collidepoint(mouse_pos):
                            pygame.draw.rect(screen, NEON_BLUE, rect, 2, border_radius=10)
                            if mouse_clicked:
                                if text == "DEVAM ET": paused = False
                                elif "CANAVARLAR" in text:
                                    enemies_on = not enemies_on
                                    if not enemies_on:
                                        for en in enemies: en.kill()
                                # Müzik kontrolü kaldırıldı
                                elif "HIZI ARTIR" in text and player.money >= 50:
                                    player.money -= 50; player.speed += 2
                                elif "ZIPLAMAYI ARTIR" in text and player.money >= 100:
                                    player.money -= 100; player.jump_power -= 3; player.double_jump_power -= 2
                                elif "YERÇEKİMİNİ AZALT" in text and player.money >= 150:
                                    player.money -= 150; player.gravity -= 0.1
                                elif text == "ÇIKIŞ": pygame.quit(); sys.exit()
                    
                    t_surf = font.render(text, True, WHITE if "---" not in text else PINK)
                    screen.blit(t_surf, (rect.centerx - t_surf.get_width()//2, rect.centery - t_surf.get_height()//2))

        pygame.display.flip()
        clock.tick(FPS)
    pygame.quit()

if __name__ == "__main__":
    main()