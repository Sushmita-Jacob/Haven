
import asyncio
import pygame
import sys
import random

pygame.init()

width = 700
height = 500

screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("Haven Hedgehog Bounce Back!")

font = pygame.font.SysFont("Arial", 36)

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

carryOn = True
clock = pygame.time.Clock()


# BACKGROUND
background = pygame.image.load("hero-bg.png").convert()
background = pygame.transform.scale(background, (width, height))


# HAVEN LOGO
logo = pygame.image.load("logo.png").convert_alpha()
logo = pygame.transform.scale(logo, (85, 50))
logo_rect = logo.get_rect(center=(50, 450))


# TRAMPOLINE
player = pygame.image.load("trampoline.png").convert_alpha()
player = pygame.transform.scale(player, (150, 150))
player_rect = player.get_rect(center=(350, 500))


# PICNIC BLANKET
blanket = pygame.image.load("picnic_blanket.png").convert_alpha()
blanket = pygame.transform.scale(blanket, (250, 250))
blanket_rect = blanket.get_rect(center=(350, 275))


# CUP
cup = pygame.image.load("cup.png").convert_alpha()
cup = pygame.transform.scale(cup, (60, 75))
cup_rect = cup.get_rect(center=(width / 2, height / 2))

# Cup collision box
cup_hitbox = pygame.Rect(0, 0, 25, 15)
cup_hitbox.center = (cup_rect.centerx, cup_rect.top + 15)


# HEDGEHOG
hedgehog_image = pygame.image.load("hedgehog.png").convert_alpha()


# SCORE
bounces = 0
score_text = font.render(
    f"Bounces: {bounces}", True, (249, 221, 96)
)

# star
star = pygame.image.load("star_haven.png").convert_alpha()
star = pygame.transform.scale(star, (50, 50))
star_rect = star.get_rect(center=(500, 200))
star_active = True
speed_boost = False
boost_time = 0
def star_respawn():
    star_rect.x = random.randint(0, width - star_rect.width)
    star_rect.y = random.randint(200, 350)

# Speed icon
lightning = pygame.image.load("lightning.png").convert_alpha()
lightning = pygame.transform.scale(lightning, (35, 35))
lightning_rect = lightning.get_rect(center=(210, 45))

class Ball:

    def __init__(self, x_pos, y_pos, radius, color, mass,
                 retention, y_speed, x_speed, id):

        self.x_pos = x_pos
        self.y_pos = y_pos
        self.radius = radius
        self.color = color
        self.mass = mass
        self.retention = retention
        self.y_speed = y_speed
        self.x_speed = x_speed
        self.id = id

        # Use hedgehog image instead of a circle
        self.image = pygame.transform.scale(
            hedgehog_image, (radius * 2, radius * 2)
        )

    def draw(self):

        screen.blit(
            self.image,
            (self.x_pos - self.radius,
             self.y_pos - self.radius)
        )

    def move(self):

        # Gravity
        self.y_speed += 0.12

        global bounces
        global score_text

        # Move the hedgehog
        if speed_boost:
            mult = 1.3
        else:
            mult = 1

        self.x_pos += self.x_speed * mult
        self.y_pos += self.y_speed * mult

        # Bounce off right wall
        if self.x_pos + self.radius >= width:

            self.x_pos = width - self.radius
            self.x_speed *= -1

            bounces += 1
            score_text = font.render(
                f"Bounces: {bounces}", True, (249, 221, 96)
            )

        # Bounce off left wall
        if self.x_pos - self.radius <= 0:

            self.x_pos = self.radius
            self.x_speed *= -1

            bounces += 1
            score_text = font.render(
                f"Bounces: {bounces}", True, (249, 221, 96)
            )

        # Bounce off top wall
        if self.y_pos - self.radius <= 0:

            self.y_pos = self.radius
            self.y_speed *= -1

            bounces += 1
            score_text = font.render(
                f"Bounces: {bounces}", True, (249, 221, 96)
            )

        # Hedgehog collision rectangle
        ball_rect = pygame.Rect(
            self.x_pos - self.radius,
            self.y_pos - self.radius,
            self.radius * 2,
            self.radius * 2
        )

        # Bounce when hedgehog lands on trampoline
        if ball_rect.colliderect(player_rect) and self.y_speed > 0:

            self.y_pos = player_rect.top - self.radius
            self.y_speed = -6


# CREATE HEDGEHOG
ball1 = Ball(100, 100, 30, "blue", 100, 0.9, 5, 4, 1)


# WINNING AND LOSING STATES
won = False
lost = False


# WINNING AND LOSING IMAGES
win_img = pygame.image.load("win.png").convert()
win_img = pygame.transform.scale(win_img, (width, height))

lose_img = pygame.image.load("lose.png").convert()
lose_img = pygame.transform.scale(lose_img, (width, height))


# ASYNCHRONOUS GAME LOOP
async def main():

    global carryOn
    global won
    global lost

    while carryOn:

        # Check events
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                carryOn = False

        keys = pygame.key.get_pressed()

        if not won and not lost:

            # Move trampoline left
            if keys[pygame.K_LEFT]:
                player_rect.x -= 4

            # Move trampoline right
            if keys[pygame.K_RIGHT]:
                player_rect.x += 4

            player_rect.clamp_ip(screen.get_rect())

            # Move hedgehog
            ball1.move()

            global star_active
            global speed_boost
            global boost_time


            # Collision rectangle for hedgehog
            ball_rect = pygame.Rect(
                ball1.x_pos - ball1.radius,
                ball1.y_pos - ball1.radius,
                ball1.radius * 2,
                ball1.radius * 2
            )

            if star_active and ball_rect.colliderect(star_rect):
                star_active = False
                speed_boost = True
                boost_time = pygame.time.get_ticks()
                star_respawn()

            if speed_boost:
                if pygame.time.get_ticks() - boost_time >= 5000:
                    speed_boost = False
                    star_active = True


            # Check if hedgehog reaches the cup
            if (cup_hitbox.collidepoint(ball1.x_pos, ball1.y_pos)
                    and ball1.y_speed > 0
                    and abs(ball1.x_pos - cup_rect.centerx) < 12):

                won = True
                print("YOU WIN!")

            # Lose if hedgehog falls below screen
            elif ball_rect.top > height:

                lost = True
                print("YOU LOSE!")

        # DRAW GAME

        if won:

            screen.blit(win_img, (0, 0))

        elif lost:

            screen.blit(lose_img, (0, 0))

        else:

            screen.blit(background, (0, 0))
            screen.blit(logo, logo_rect)
            screen.blit(blanket, blanket_rect)
            screen.blit(player, player_rect)
            screen.blit(cup, cup_rect)
            screen.blit(score_text, (20, 20))

            if star_active:
                screen.blit(star, star_rect)
            else:
                screen.blit(lightning, lightning_rect)

            ball1.draw()

        pygame.display.flip()

        clock.tick(60)

        # Required for asynchronous execution
        await asyncio.sleep(0)

    pygame.quit()


# RUN GAME
asyncio.run(main())
