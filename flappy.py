import curses
import time
import random
import os

# Installation Note: pip install windows-curses (Windows)

class Config:
    WIN_HEIGHT = 25
    WIN_WIDTH = 80
    BIRD_START_X = 15
    BIRD_START_Y = 12
    GRAVITY = 0.10
    JUMP_IMPULSE = -0.9
    PIPE_WIDTH = 7
    PIPE_SPACING = 40
    GAP_SIZE_MIN = 10
    GAP_SIZE_MAX = 12
    BASE_SPEED = 0.38
    HIGHSCORE_FILE = "highscore.txt"

class Bird:
    def __init__(self):
        self.y = float(Config.WIN_HEIGHT // 2)
        self.x = Config.BIRD_START_X
        self.velocity = 0.0
        self.flap_tick = 0

    def jump(self):
        self.velocity = Config.JUMP_IMPULSE

    def update(self, dt):
        # Scale movement by delta time (normalized to 60fps)
        self.velocity += Config.GRAVITY * dt
        self.y += self.velocity * dt
        self.flap_tick = (self.flap_tick + (10 * dt)) % 10

    def draw(self, stdscr, y_off, x_off):
        y, x = int(self.y) + y_off, int(self.x) + x_off
        eye = 'o' if self.flap_tick < 5 else 'O'
        # Bird tilt based on velocity
        wing = "_" if self.velocity < 0 else "~"
        try:
            stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
            if self.velocity < 0: # Rising
                stdscr.addstr(y, x + 1, wing)
                stdscr.addstr(y + 1, x, f"({eye})>")
            else: # Falling
                stdscr.addstr(y, x, f"({eye})>")
                stdscr.addstr(y + 1, x + 1, wing)
            stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
        except curses.error:
            pass

class Pipe:
    def __init__(self, x):
        self.x = float(x)
        self.gap_y = random.randint(4, Config.WIN_HEIGHT - Config.GAP_SIZE_MAX - 4)
        self.gap_size = random.randint(Config.GAP_SIZE_MIN, Config.GAP_SIZE_MAX)
        self.passed = False
        self.is_golden = random.random() < 0.05 # 5% chance for golden gap

    def update(self, dt, speed):
        self.x -= speed * dt

    def draw(self, stdscr, y_off, x_off):
        x_int = int(self.x)
        if x_int + Config.PIPE_WIDTH < 0 or x_int >= Config.WIN_WIDTH:
            return

        pipe_color = curses.color_pair(4) if self.is_golden else curses.color_pair(2)
        shadow_color = curses.color_pair(3) | curses.A_DIM
        
        top_cap = "▄" * Config.PIPE_WIDTH
        bot_cap = "▀" * Config.PIPE_WIDTH
        body_full = "▌" + "█" * (Config.PIPE_WIDTH - 2) + "▐"

        for y in range(1, Config.WIN_HEIGHT - 1):
            if y < self.gap_y or y >= self.gap_y + self.gap_size:
                draw_y = y + y_off
                draw_x = x_int + x_off
                
                char_seg = body_full
                if y == self.gap_y - 1: char_seg = top_cap
                elif y == self.gap_y + self.gap_size: char_seg = bot_cap
                
                # Manual clipping relative to x_off
                actual_x = draw_x
                actual_seg = char_seg
                
                # Left clip
                if actual_x < x_off + 1:
                    diff = (x_off + 1) - actual_x
                    actual_seg = actual_seg[diff:]
                    actual_x = x_off + 1
                    
                # Right clip
                right_bound = x_off + Config.WIN_WIDTH - 1
                if actual_x + len(actual_seg) > right_bound:
                    limit = right_bound - actual_x
                    actual_seg = actual_seg[:limit]

                if actual_seg and len(actual_seg) > 0:
                    try:
                        stdscr.attron(pipe_color)
                        stdscr.addstr(draw_y, actual_x, actual_seg)
                        # Shadow logic
                        shadow_x = x_int + Config.PIPE_WIDTH + x_off
                        if shadow_x < right_bound:
                            stdscr.attron(shadow_color)
                            stdscr.addstr(draw_y, shadow_x, "░")
                        stdscr.attroff(pipe_color | shadow_color)
                    except: pass

class Game:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        h, w = stdscr.getmaxyx()
        self.y_off = (h - Config.WIN_HEIGHT) // 2
        self.x_off = (w - Config.WIN_WIDTH) // 2
        self.bird = Bird()
        self.pipes = [Pipe(Config.WIN_WIDTH + i * Config.PIPE_SPACING) for i in range(3)]
        self.score = 0
        self.high_score = self.load_high_score()
        self.speed = Config.BASE_SPEED
        self.game_over = False
        self.frames = 0
        self.setup_curses()

    def setup_curses(self):
        curses.curs_set(0)
        self.stdscr.nodelay(1)
        self.stdscr.timeout(1) # Fast polling for responsiveness
        curses.start_color()
        # Optimize rendering pipes/border
        self.stdscr.idlok(True) 
        self.stdscr.scrollok(False)
        curses.init_pair(1, curses.COLOR_YELLOW, curses.COLOR_BLACK)
        curses.init_pair(2, curses.COLOR_GREEN, curses.COLOR_BLACK)
        curses.init_pair(3, curses.COLOR_WHITE, curses.COLOR_BLACK)
        curses.init_pair(4, curses.COLOR_YELLOW, curses.COLOR_BLACK) # Golden
        curses.init_pair(5, curses.COLOR_CYAN, curses.COLOR_BLACK)
        curses.init_pair(6, curses.COLOR_RED, curses.COLOR_BLACK)

    def load_high_score(self):
        if os.path.exists(Config.HIGHSCORE_FILE):
            try:
                with open(Config.HIGHSCORE_FILE, "r") as f:
                    return int(f.read().strip())
            except:
                return 0
        return 0

    def save_high_score(self):
        with open(Config.HIGHSCORE_FILE, "w") as f:
            f.write(str(self.high_score))

    def reset(self):
        self.bird = Bird()
        self.pipes = [Pipe(Config.WIN_WIDTH + i * Config.PIPE_SPACING) for i in range(3)]
        self.score = 0
        self.speed = Config.BASE_SPEED
        self.game_over = False

    def draw_border(self):
        self.stdscr.attron(curses.color_pair(3))
        for x in range(Config.WIN_WIDTH):
            self.stdscr.addstr(self.y_off, x + self.x_off, "═")
            self.stdscr.addstr(self.y_off + Config.WIN_HEIGHT - 1, x + self.x_off, "═")
        for y in range(Config.WIN_HEIGHT):
            self.stdscr.addstr(y + self.y_off, self.x_off, "║")
            self.stdscr.addstr(y + self.y_off, self.x_off + Config.WIN_WIDTH - 1, "║")
        self.stdscr.addstr(self.y_off, self.x_off, "╔")
        self.stdscr.addstr(self.y_off, self.x_off + Config.WIN_WIDTH - 1, "╗")
        self.stdscr.addstr(self.y_off + Config.WIN_HEIGHT - 1, self.x_off, "╚")
        self.stdscr.addstr(self.y_off + Config.WIN_HEIGHT - 1, self.x_off + Config.WIN_WIDTH - 1, "╝")
        self.stdscr.attroff(curses.color_pair(3))

    def draw_ground(self):
        self.stdscr.attron(curses.color_pair(5))
        ground_pattern = "▙▄▟ "
        offset = int(self.frames * 0.5) % len(ground_pattern)
        for x in range(1, Config.WIN_WIDTH - 1):
            char = ground_pattern[(x + offset) % len(ground_pattern)]
            try:
                self.stdscr.addstr(self.y_off + Config.WIN_HEIGHT - 2, x + self.x_off, char)
            except: pass
        self.stdscr.attroff(curses.color_pair(5))

    def draw_hud(self):
        hud = f" SCORE: {self.score} | HIGH: {self.high_score} | SPEED: {self.speed:.1f} "
        self.stdscr.attron(curses.color_pair(3) | curses.A_REVERSE)
        self.stdscr.addstr(self.y_off, self.x_off + (Config.WIN_WIDTH - len(hud)) // 2, hud)
        self.stdscr.attroff(curses.color_pair(3) | curses.A_REVERSE)

    def check_collision(self):
        # Highly forgiving hit-box (inner-rect only)
        # Bird visual width is 4, but hit-box is 2
        # Bird visual height is 2, but hit-box is 1.5
        
        # Floor/Ceiling
        if self.bird.y <= 0.5 or self.bird.y >= Config.WIN_HEIGHT - 3.5:
            return True
        
        for pipe in self.pipes:
            # Check if bird is horizontally within pipe bounds (with buffer)
            if pipe.x - 2.5 < self.bird.x < pipe.x + Config.PIPE_WIDTH - 0.5:
                # Check vertical gap (forgivingly)
                # We check the center of the bird and its bottom edge
                bird_top = self.bird.y + 0.3
                bird_bot = self.bird.y + 1.2
                
                if bird_top < pipe.gap_y or bird_bot >= pipe.gap_y + pipe.gap_size:
                    return True
        return False

    def update(self, dt):
        if self.game_over:
            return

        self.frames += 1
        self.bird.update(dt)

        for pipe in self.pipes:
            pipe.update(dt, self.speed)
            if not pipe.passed and pipe.x + Config.PIPE_WIDTH < self.bird.x:
                pipe.passed = True
                increment = 5 if pipe.is_golden else 1
                self.score += increment
                if self.score > self.high_score:
                    self.high_score = self.score
                if self.score % 10 == 0:
                    self.speed *= 1.1

        # Remove off-screen pipes and add new ones
        if self.pipes[0].x + Config.PIPE_WIDTH < 0:
            self.pipes.pop(0)
            new_x = self.pipes[-1].x + Config.PIPE_SPACING
            self.pipes.append(Pipe(new_x))

        if self.check_collision():
            self.game_over = True
            self.save_high_score()

    def draw(self):
        # Update offsets for resize handling
        h, w = self.stdscr.getmaxyx()
        self.y_off = max(0, (h - Config.WIN_HEIGHT) // 2)
        self.x_off = max(0, (w - Config.WIN_WIDTH) // 2)

        self.stdscr.erase()
        self.draw_border()
        self.draw_ground()
        for pipe in self.pipes:
            pipe.draw(self.stdscr, self.y_off, self.x_off)
        self.bird.draw(self.stdscr, self.y_off, self.x_off)
        self.draw_hud()

        if self.game_over:
            self.draw_game_over()
        
        # Performance trick: wnoutrefresh stores current state, doupdate applies diff
        # In this simple case refresh() is okay, but doupdate is the gold standard for max FPS
        self.stdscr.refresh()

    def draw_game_over(self):
        msg = [
            r"  ____   _    __  __ _____    _____     _______ ____  ",
            r" / ___| / \  |  \/  | ____|  / _ \ \   / / ____|  _ \ ",
            r"| |  _ / _ \ | |\/| |  _|   | | | \ \ / /|  _| | |_) |",
            r"| |_| / ___ \| |  | | |___  | |_| |\ V / | |___|  _ < ",
            r" \____/_/   \_\_|  |_|_____|  \___/  \_/  |_____|_| \_\\"
        ]
        
        y_center = self.y_off + Config.WIN_HEIGHT // 2 - 5
        for i, line in enumerate(msg):
            self.stdscr.attron(curses.color_pair(6) | curses.A_BOLD)
            self.stdscr.addstr(y_center + i, self.x_off + (Config.WIN_WIDTH - len(line)) // 2, line)
            self.stdscr.attroff(curses.color_pair(6) | curses.A_BOLD)

        score_res = f"FINAL SCORE: {self.score}"
        prompt = "PRESS 'R' TO RESTART OR 'Q' TO QUIT"
        self.stdscr.addstr(y_center + 7, self.x_off + (Config.WIN_WIDTH - len(score_res)) // 2, score_res, curses.color_pair(3))
        self.stdscr.addstr(y_center + 9, self.x_off + (Config.WIN_WIDTH - len(prompt)) // 2, prompt, curses.color_pair(3) | curses.A_BLINK)

    def start_screen(self):
        while True:
            # Re-calculate offsets in case of resize on start screen
            h, w = self.stdscr.getmaxyx()
            self.y_off = max(0, (h - Config.WIN_HEIGHT) // 2)
            self.x_off = max(0, (w - Config.WIN_WIDTH) // 2)

            self.stdscr.erase()
            self.draw_border()
            
            title = [
                r"  _____ _      _    ____  ______ __   __  ____ ___ ____  ____  ",
                r" |  ___| |    / \  |  _ \|  _ \ \ \ / / | __ )_ _|  _ \|  _ \ ",
                r" | |_  | |   / _ \ | |_) | |_) \ \ V /  |  _ \| || |_) | | | |",
                r" |  _| | |__/ ___ \|  __/|  __/   | |   | |_) | ||  _ <| |_| |",
                r" |_|   |____/_/   \_\_|   |_|      |_|   |____/___|_| \_\____/ "
            ]
            
            y_start = self.y_off + 4
            for i, line in enumerate(title):
                self.stdscr.addstr(y_start + i, self.x_off + (Config.WIN_WIDTH - len(line)) // 2, line, curses.color_pair(1) | curses.A_BOLD)

            instr = [
                "╔══════════════════════════════════════╗",
                "║              CONTROLS                ║",
                "╠══════════════════════════════════════╣",
                "║  SPACE - JUMP    |    R - RESTART    ║",
                "║  Q     - QUIT    |    ESC - EXIT     ║",
                "╚══════════════════════════════════════╝",
                "",
                "        >>> PRESS SPACE TO START <<<    "
            ]
            
            y_instr = y_start + len(title) + 2
            for i, line in enumerate(instr):
                attr = curses.color_pair(3)
                if "PRESS SPACE" in line:
                    attr |= curses.A_BOLD | curses.A_BLINK
                self.stdscr.addstr(y_instr + i, self.x_off + (Config.WIN_WIDTH - len(line)) // 2, line, attr)

            self.stdscr.refresh()
            key = self.stdscr.getch()
            if key == ord(' '):
                break
            if key in [ord('q'), ord('Q'), 27]:
                return False
        return True

    def run(self):
        if not self.start_screen():
            return

        last_time = time.perf_counter()
        while True:
            current_time = time.perf_counter()
            dt = min(2.0, (current_time - last_time) * 60.0) # Cap dt at 2.0 frames
            last_time = current_time

            key = self.stdscr.getch()
            
            if key == ord(' '):
                # Jump physics are now smooth and frame-rate independent
                if not self.game_over and self.bird.velocity >= -0.5:
                    self.bird.jump()
                    try: print('\a', end='', flush=True) 
                    except: pass
            elif key in [ord('r'), ord('R')]:
                self.reset()
            elif key in [ord('q'), ord('Q'), 27]:
                break

            self.update(dt)
            self.draw()

def main(stdscr):
    # Ensure terminal is large enough
    h, w = stdscr.getmaxyx()
    if h < Config.WIN_HEIGHT or w < Config.WIN_WIDTH:
        stdscr.addstr(0, 0, f"Terminal too small! Need {Config.WIN_WIDTH}x{Config.WIN_HEIGHT}.")
        stdscr.addstr(1, 0, "Current: {}x{}".format(w, h))
        stdscr.addstr(2, 0, "Press any key to exit...")
        stdscr.getch()
        return

    game = Game(stdscr)
    game.run()

if __name__ == "__main__":
    curses.wrapper(main)
