import math
import random
import pygame

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 500
PLAYER_START_X = 370
PLAYER_START_Y = 380
ENEMY_START_Y_MIN = 50
ENEMY_START_Y_MAX = 150

# Slower enemy speeds for easier gameplay
ENEMY_SPEED_X = 2
ENEMY_SPEED_Y = 20

BULLET_SPEED_Y = 10
COLLISION_DISTANCE = 27

# Initialize Pygame
pygame.init()

# Create the screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Space Invader")

# Fallback colors in case image files are missing
BG_COLOR = (20, 20, 40)
PLAYER_COLOR = (0, 191, 255)
ENEMY_COLOR = (255, 69, 0)
BULLET_COLOR = (255, 255, 0)

# Player position and movement variables
playerX = PLAYER_START_X
playerY = PLAYER_START_Y
playerX_change = 0

# Enemy lists
enemyX = []
enemyY = []
enemyX_change = []
enemyY_change = []
num_of_enemies = 6
for _i in range(num_of_enemies):
    enemyX.append(random.randint(0, SCREEN_WIDTH - 64))
    enemyY.append(random.randint(ENEMY_START_Y_MIN, ENEMY_START_Y_MAX))
    enemyX_change.append(ENEMY_SPEED_X)
    enemyY_change.append(ENEMY_SPEED_Y)

# Bullet variables
bulletX = 0
bulletY = PLAYER_START_Y
bulletX_change = 0
bulletY_change = BULLET_SPEED_Y
bullet_state = "ready"

# Score, Level, and Lives
score_value = 0
font = pygame.font.Font("freesansbold.ttf", 32)
textX = 10
textY = 10

level = 1
lives = 3
banner = 0

# Game Over Text
over_font = pygame.font.Font("freesansbold.ttf", 64)


def show_score(x, y):
    score = font.render(
        "Score : " + str(score_value) + "   Level : " + str(level),
        True,
        (255, 255, 255),
    )
    screen.blit(score, (x, y))


def game_over_text():
    over_text = over_font.render("GAME OVER", True, (255, 255, 255))
    screen.blit(over_text, (200, 250))


def player(x, y):
    pygame.draw.rect(screen, PLAYER_COLOR, (x, y, 64, 64))


def enemy(x, y, i):
    pygame.draw.rect(screen, ENEMY_COLOR, (x, y, 64, 64))


def fire_bullet(x, y):
    global bullet_state
    bullet_state = "fire"
    pygame.draw.rect(screen, BULLET_COLOR, (x + 24, y + 10, 16, 16))


def isCollision(enemyX, enemyY, bulletX, bulletY):
    distance = math.sqrt(
        (enemyX - bulletX) ** 2 + (enemyY - bulletY) ** 2
    )
    return distance < COLLISION_DISTANCE


# Game loop
running = True
while running:
    screen.fill(BG_COLOR)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT or event.key == pygame.K_a:
                playerX_change = -5
            if event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                playerX_change = 5
            if event.key == pygame.K_SPACE and bullet_state == "ready":
                bulletX = playerX
                fire_bullet(bulletX, bulletY)

        if event.type == pygame.KEYUP and event.key in [
            pygame.K_LEFT,
            pygame.K_RIGHT,
            pygame.K_a,
            pygame.K_d,
        ]:
            playerX_change = 0

    # Player Movement
    playerX += playerX_change * (1 + level / 10)
    playerX = max(0, min(playerX, SCREEN_WIDTH - 64))

    # Enemy Movement
    for i in range(num_of_enemies):
        if lives <= 0:  # Game Over Condition
            for j in range(num_of_enemies):
                enemyY[j] = 2000
            game_over_text()
            break

        if enemyY[i] > 340:  # an enemy reached the bottom: lose a life
            lives -= 1
            enemyY[i] = ENEMY_START_Y_MIN

        # Slower scaling formula so enemies ramp up more gently
        enemyX[i] += enemyX_change[i] * (1 + (level - 1) / 10)
        if enemyX[i] <= 0 or enemyX[i] >= SCREEN_WIDTH - 64:
            enemyX_change[i] *= -1
            enemyY[i] += enemyY_change[i]

        # Collision Check
        if isCollision(enemyX[i], enemyY[i], bulletX, bulletY):
            bulletY = PLAYER_START_Y
            bullet_state = "ready"
            score_value += 1
            if score_value % 5 == 0:  # level up every 5 points
                level += 1
                banner = 60  # show the LEVEL text for 60 frames (1 second)
            enemyX[i] = random.randint(0, SCREEN_WIDTH - 64)
            enemyY[i] = random.randint(ENEMY_START_Y_MIN, ENEMY_START_Y_MAX)

        enemy(enemyX[i], enemyY[i], i)

    # Bullet Movement
    if bulletY <= 0:
        bulletY = PLAYER_START_Y
        bullet_state = "ready"
    elif bullet_state == "fire":
        fire_bullet(bulletX, bulletY)
        bulletY -= min(bulletY_change + level, 20)

    player(playerX, playerY)
    show_score(textX, textY)

    for k in range(lives):  # one small square for each life
        pygame.draw.rect(screen, PLAYER_COLOR, (750 - k * 40, 10, 24, 24))

    if banner > 0:  # the LEVEL text, shown for 60 frames
        banner -= 1
        screen.blit(
            over_font.render("LEVEL " + str(level), True, (255, 255, 0)),
            (250, 200),
        )

    pygame.display.update()

pygame.quit()