import pygame
import sys
import random
import cv2
import cvzone
from cvzone.HandTrackingModule import HandDetector

# Initialize Pygame
pygame.init()

# --- CONSTANTS & SETTINGS ---
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 300
FPS = 30  # Decreased from 60 to slow down processing and match webcam refresh rates

# Colors (R, G, B)
WHITE = (247, 247, 247)
GREY = (83, 83, 83)
RED = (139, 0, 0)

# Set up the display window
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Gesture Controlled Dino Game")
clock = pygame.time.Clock()

# --- COMPUTER VISION INITIALIZATION ---
# Try index 0. If it still fails, change the 0 to 1 or 2 depending on your system's ports.
cap = cv2.VideoCapture(0) 
detector = HandDetector(detectionCon=0.8, maxHands=1)

# --- GAME OBJECT CLASSES ---

class Dino:
    def __init__(self):
        self.width = 40
        self.height = 40
        self.x = 50
        self.y = SCREEN_HEIGHT - self.height - 20
        self.color = GREY
        
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        
        # Slower, floating jump physics
        self.is_jumping = False
        self.jump_velocity = 10  # Reduced for a lighter, slower jump
        self.velocity_y = self.jump_velocity
        self.gravity = 0.5       # Lower gravity value so it falls gently

    def handle_jump(self, trigger_jump):
        # Can be jumped by EITHER Space/Up keys OR the gesture trigger
        keys = pygame.key.get_pressed()
        if (keys[pygame.K_SPACE] or keys[pygame.K_UP] or trigger_jump) and not self.is_jumping:
            self.is_jumping = True

        if self.is_jumping:
            self.y -= self.velocity_y
            self.velocity_y -= self.gravity
            
            floor_y = SCREEN_HEIGHT - self.height - 20
            if self.y >= floor_y:
                self.y = floor_y
                self.is_jumping = False
                self.velocity_y = self.jump_velocity
        
        self.rect.y = self.y

    def draw(self):
        pygame.draw.rect(screen, self.color, self.rect)


class Cactus:
    def __init__(self):
        self.width = 20
        self.height = 40
        self.x = SCREEN_WIDTH + 20
        self.y = SCREEN_HEIGHT - self.height - 20
        self.color = RED
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        self.speed = 4  # Decreased from 6 to make the movement significantly slower

    def move(self):
        self.x -= self.speed
        if self.x < -self.width:
            self.x = SCREEN_WIDTH + random.randint(100, 300)
        
        self.rect.x = self.x

    def draw(self):
        pygame.draw.rect(screen, self.color, self.rect)


# --- MAIN GAME LOOP ---

def main():
    dino = Dino()
    cactus = Cactus()
    score = 0
    font = pygame.font.SysFont("Arial", 20)
    
    running = True
    while running:
        # 1. Capture Camera Frame & Look for Hand Gestures
        success, img = cap.read()
        jump_signal = False
        
        if success:
            # Flip image horizontally for intuitive mirror mode
            img = cv2.flip(img, 1)
            hands, img = detector.findHands(img, flipType=False)
            
            if hands:
                hand = hands[0]
                # fingersUp counts which fingers are extended: [Thumb, Index, Middle, Ring, Pinky]
                fingers = detector.fingersUp(hand)
                
                # Trigger jump if Hand is raised up completely open [1, 1, 1, 1, 1]
                if sum(fingers) >= 4:
                    jump_signal = True
            
            # Display tracking window
            cv2.imshow("Hand Control Feed (Keep Open)", img)
            # Necessary tick for OpenCV window processing
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        # 2. Pygame Event Handling 
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # 3. Update Positions using the jump signal
        dino.handle_jump(jump_signal)
        cactus.move()
        score += 0.05  # Slower scoring rate to match the overall speed

        # 4. Collision Detection
        if dino.rect.colliderect(cactus.rect):
            print(f"Game Over! Final Score: {int(score)}")
            running = False

        # 5. Drawing Output
        screen.fill(WHITE)
        pygame.draw.line(screen, GREY, (0, SCREEN_HEIGHT - 20), (SCREEN_WIDTH, SCREEN_HEIGHT - 20), 2)
        
        dino.draw()
        cactus.draw()
        
        score_surface = font.render(f"Score: {int(score)}", True, GREY)
        screen.blit(score_surface, (SCREEN_WIDTH - 120, 10))

        pygame.display.flip()
        clock.tick(FPS)

    # Cleanup open windows cleanly
    cap.release()
    cv2.destroyAllWindows()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()