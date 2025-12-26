import tkinter as tk
from tkinter import messagebox
import random
import os


try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except Exception:
    PIL_AVAILABLE = False


ASSETS_DIR = "assets"
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FPS = 80
MOVE_SPEED = 10
INITIAL_TIME = 60  # seconds
EVOLUTION_THRESHOLDS = [7, 15, 20, 25, 33, 37, 45, 50, 55, 60, 65, 70]

BACKGROUND_FILE = "background.png"
FISH_FILES = [
    "nemo.png","marlin.png","dory.png","fauna.png","purple.png",
    "turtle.png","fish2-.png","fish.png ","whale.png","bruce.png",
    "BALEIA.png","orange.png",
]
FOOD_FILES = ("food1.png", "food2.png", "food3.png")


# IMAGE LOADING 
def load_image(filename, target_w=None, target_h=None):
    path = os.path.join(ASSETS_DIR, filename)
    if not os.path.exists(path):
        print(f"[WARNING] Missing: {filename}")
        return None

    try:
        if PIL_AVAILABLE:
            img = Image.open(path).convert("RGBA")
            if target_w and target_h:
                img = img.resize((target_w, target_h), Image.LANCZOS)
            return ImageTk.PhotoImage(img)
        else:
            return tk.PhotoImage(file=path)
    except Exception as e:
        print(f"[ERROR] Could not load {filename}: {e}")
        return None



class NemoGame:
    def __init__(self, root):
        self.root = root
        root.title("🐠 feeding Nemo 🦈")
        root.resizable(False, False)

        if not os.path.exists(ASSETS_DIR):
            os.makedirs(ASSETS_DIR, exist_ok=True)

        self.canvas = tk.Canvas(root, width=WINDOW_WIDTH, height=WINDOW_HEIGHT, highlightthickness=0)
        self.canvas.pack()

        # Load assets
        self.bg_img = load_image(BACKGROUND_FILE, WINDOW_WIDTH, WINDOW_HEIGHT)
        self.fish_imgs = [
            load_image(FISH_FILES[0], 80, 60),
            load_image(FISH_FILES[1], 100, 74),
            load_image(FISH_FILES[2], 110, 82),
            load_image(FISH_FILES[3], 130, 90),
            load_image(FISH_FILES[4], 160, 110),
            load_image(FISH_FILES[5], 180, 130),
            load_image(FISH_FILES[6], 190, 140),
            load_image(FISH_FILES[7], 200, 150),
            load_image(FISH_FILES[8], 210, 160),
            load_image(FISH_FILES[9], 230, 180),
            load_image(FISH_FILES[10], 250, 200),
            load_image(FISH_FILES[11], 280, 210),
        ]

        self.food_img = [
            load_image(FOOD_FILES[0], 40, 40),
            load_image(FOOD_FILES[1], 50, 50),
            load_image(FOOD_FILES[2], 45, 45),
        ]

        # background
        if self.bg_img:
            self.canvas.create_image(0, 0, anchor="nw", image=self.bg_img)
        else:
            self.canvas.create_rectangle(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT, fill="#1e90ff", outline="")

        
        self.score = 0
        self.time_left = INITIAL_TIME
        self.score_text = self.canvas.create_text(
            12, 12, anchor="nw", text=f"Score: {self.score}", font=("Arial", 16, "bold"), fill="white"
        )
        self.timer_text = self.canvas.create_text(
            WINDOW_WIDTH - 12, 12, anchor="ne", text=f"Time: {self.time_left}s",
            font=("Arial", 16, "bold"), fill="white"
        )

        # Fish 
        self.fish_x = WINDOW_WIDTH // 2
        self.fish_y = WINDOW_HEIGHT // 2
        self.current_evolution = 0
        self.fish_item = None
        self.create_fish_item()

        # Food
        self.food_item = None
        self.food_pos = (0, 0)
        self.spawn_food()

        # Movement
        self.moving = {"Left": False, "Right": False, "Up": False, "Down": False}

        # Bubbles
        self.bubbles = []
        self.create_initial_bubbles(12)

        # Controls
        self.canvas.focus_set()
        self.canvas.bind("<Motion>", self.on_mouse_move)
        self.canvas.bind_all("<KeyPress>", self.on_key_press)
        self.canvas.bind_all("<KeyRelease>", self.on_key_release)

        # Keep image references
        images = []
        if self.bg_img:
            images.append(self.bg_img)
        images += [img for img in self.fish_imgs if img]
        images += [img for img in self.food_img if img]
        self._image_refs = images

        # Start loops
        self.running = True
        self.root.after(int(1000 / FPS), self.game_loop)
        self.root.after(1000, self.timer_tick)

   
    def create_initial_bubbles(self, n):
        for _ in range(n):
            self.create_bubble(random.randint(0, WINDOW_WIDTH),
                               random.randint(WINDOW_HEIGHT // 2, WINDOW_HEIGHT - 40),
                               random.uniform(0.6, 1.8))

    def create_bubble(self, x, y, speed):
        r = random.randint(4, 12)
        item = self.canvas.create_oval(x - r, y - r, x + r, y + r, fill="", outline="white", width=1)
        self.bubbles.append((item, speed))

    # FISH
    def create_fish_item(self):
        if self.fish_item:
            self.canvas.delete(self.fish_item)
        img = self.get_current_fish_image()
        if img:
            self.fish_item = self.canvas.create_image(self.fish_x, self.fish_y, image=img)
        else:
            w, h = self.get_fish_size()
            self.fish_item = self.canvas.create_oval(
                self.fish_x - w // 2, self.fish_y - h // 2,
                self.fish_x + w // 2, self.fish_y + h // 2, fill="#ffcc00", outline=""
            )

    def get_current_fish_image(self):
        idx = min(self.current_evolution, len(self.fish_imgs) - 1)
        return self.fish_imgs[idx]

    def get_fish_size(self):
        sizes = [(60, 44), (85, 62), (95, 70), (130, 90), (150, 100), (170, 115),
                 (180, 125), (200, 120), (210, 135), (230, 140), (240, 155), (250, 165)]
        idx = min(self.current_evolution, len(sizes) - 1)
        return sizes[idx]
    #food
    def spawn_food(self):
        if self.food_item:
            self.canvas.delete(self.food_item)
        fx = random.randint(40, WINDOW_WIDTH - 40)
        fy = random.randint(80, WINDOW_HEIGHT - 100)

        available_foods = [img for img in self.food_img if img]
        if available_foods:
            chosen_img = random.choice(available_foods)
            self.food_item = self.canvas.create_image(fx, fy, image=chosen_img)
        else:
            self.food_item = self.canvas.create_oval(fx - 12, fy - 12, fx + 12, fy + 12, fill="#ff99cc", outline="")
        self.food_pos = (fx, fy)

    
    def on_mouse_move(self, event):
        if not self.running:
            return
        x = max(20, min(WINDOW_WIDTH - 20, event.x))
        y = max(20, min(WINDOW_HEIGHT - 20, event.y))
        self.fish_x, self.fish_y = x, y

        fish_type = self.canvas.type(self.fish_item)
        if fish_type == "image":
            self.canvas.coords(self.fish_item, x, y)
        else:
            w, h = self.get_fish_size()
            self.canvas.coords(self.fish_item, x - w//2, y - h//2, x + w//2, y + h//2)

    def on_key_press(self, event):
        if event.keysym in self.moving:
            self.moving[event.keysym] = True

    def on_key_release(self, event):
        if event.keysym in self.moving:
            self.moving[event.keysym] = False

    
    def check_collision_with_food(self):
        if not self.food_item or not self.fish_item:
            return False
        fish_bbox = self.canvas.bbox(self.fish_item)
        food_bbox = self.canvas.bbox(self.food_item)
        if not fish_bbox or not food_bbox:
            return False
        return not (
            fish_bbox[2] < food_bbox[0] or
            fish_bbox[0] > food_bbox[2] or
            fish_bbox[3] < food_bbox[1] or
            fish_bbox[1] > food_bbox[3]
        )

    def timer_tick(self):
        if not self.running:
            return
        self.time_left -= 1
        self.canvas.itemconfigure(self.timer_text, text=f"Time: {self.time_left}s")
        if self.time_left <= 0:
            self.end_game()
        else:
            self.root.after(1000, self.timer_tick)

    def end_game(self):
        self.running = False
        messagebox.showinfo("Game Over", f"Time's up! Final score: {self.score}")

    def get_evolution_stage(self):
        for i, threshold in enumerate(EVOLUTION_THRESHOLDS):
            if self.score < threshold:
                return min(i, len(self.fish_imgs) - 1)
        return len(self.fish_imgs) - 1

    def on_eat_food(self):
        self.score += 1
        self.canvas.itemconfigure(self.score_text, text=f"Score: {self.score}")
        self.spawn_food()

        new_stage = self.get_evolution_stage()
        if new_stage != self.current_evolution:
            self.current_evolution = new_stage
            self.create_fish_item()

            msg = random.choice(["✨ EXCELLENT! ✨", "✨ GOOD JOB! ✨", "✨ AMAZING! ✨"])
            self.canvas.create_text(
                self.fish_x, self.fish_y - 40,
                text=msg,
                font=("Arial", 14, "bold"),
                fill="yellow",
                tags="evo_text"
            )
            self.root.after(800, lambda: self.canvas.delete("evo_text"))

    
    def game_loop(self):
        if not self.running:
            return

        dx = dy = 0
        if self.moving["Left"]:
            dx -= MOVE_SPEED
        if self.moving["Right"]:
            dx += MOVE_SPEED
        if self.moving["Up"]:
            dy -= MOVE_SPEED
        if self.moving["Down"]:
            dy += MOVE_SPEED

        new_x = max(20, min(WINDOW_WIDTH - 20, self.fish_x + dx))
        new_y = max(20, min(WINDOW_HEIGHT - 20, self.fish_y + dy))

        self.canvas.move(self.fish_item, new_x - self.fish_x, new_y - self.fish_y)
        self.fish_x, self.fish_y = new_x, new_y

        # Bubbles
        for item, speed in list(self.bubbles):
            self.canvas.move(item, 0, -speed)
            bbox = self.canvas.bbox(item)
            if bbox and bbox[3] < -10:
                newx = random.randint(20, WINDOW_WIDTH - 20)
                newy = WINDOW_HEIGHT + random.randint(10, 50)
                self.canvas.coords(item, newx - 6, newy - 6, newx + 6, newy + 6)

        # Check collision
        if self.check_collision_with_food():
            self.on_eat_food()

        self.root.after(int(1000 / FPS), self.game_loop)



if __name__ == "__main__":
    root = tk.Tk()
    game = NemoGame(root)
    root.mainloop()
