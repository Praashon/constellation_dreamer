import random
import math
import time
from dataclasses import dataclass


@dataclass
class Star:
    x: float
    y: float
    brightness: int


class ConstellationDreamer:
    def __init__(self, width=80, height=24):
        self.width = width
        self.height = height
        self.canvas = [[' ' for _ in range(width)] for _ in range(height)]
        self.stars = []
        
    def birth_stars(self, count=50):
        brightness_levels = ['·', '∘', '○', '●', '✦', '✧', '★']
        
        for _ in range(count):
            x = random.uniform(0, self.width - 1)
            y = random.uniform(0, self.height - 1)
            brightness = random.randint(0, len(brightness_levels) - 1)
            
            star = Star(x, y, brightness)
            self.stars.append(star)
            
            canvas_x = int(x)
            canvas_y = int(y)
            
            if 0 <= canvas_x < self.width and 0 <= canvas_y < self.height:
                self.canvas[canvas_y][canvas_x] = brightness_levels[brightness]
    
    def find_constellation_patterns(self, max_distance=15):
        connections = []
        
        for i, star1 in enumerate(self.stars):
            for j, star2 in enumerate(self.stars[i+1:], i+1):
                distance = math.sqrt((star1.x - star2.x)**2 + (star1.y - star2.y)**2)
                
                if distance < max_distance and random.random() > 0.7:
                    connections.append((star1, star2))
        
        return connections
    
    def draw_constellation_lines(self, connections):
        for star1, star2 in connections:
            x1, y1 = int(star1.x), int(star1.y)
            x2, y2 = int(star2.x), int(star2.y)
            
            steps = max(abs(x2 - x1), abs(y2 - y1))
            
            if steps == 0:
                continue
                
            for step in range(steps):
                t = step / steps
                x = int(x1 + (x2 - x1) * t)
                y = int(y1 + (y2 - y1) * t)
                
                if 0 <= x < self.width and 0 <= y < self.height:
                    if self.canvas[y][x] == ' ':
                        self.canvas[y][x] = '─' if abs(x2 - x1) > abs(y2 - y1) else '│'
    
    def add_shooting_star(self):
        y = random.randint(2, self.height - 3)
        
        for x in range(self.width - 10, self.width):
            if 0 <= y < self.height and 0 <= x < self.width:
                if self.canvas[y][x] == ' ':
                    self.canvas[y][x] = '~'
    
    def render(self):
        sky = []
        border = '═' * self.width
        
        sky.append(f"╔{border}╗")
        
        for row in self.canvas:
            sky.append(f"║{''.join(row)}║")
        
        sky.append(f"╚{border}╝")
        
        return '\n'.join(sky)
    
    def whisper_constellation_name(self):
        prefixes = ['The', 'Ancient', 'Eternal', 'Mystic', 'Celestial', 'Wandering']
        nouns = ['Dreamer', 'Voyager', 'Guardian', 'Phoenix', 'Dragon', 'Serpent', 
                 'Archer', 'Dancer', 'Weaver', 'Keeper', 'Wanderer', 'Seeker']
        
        return f"{random.choice(prefixes)} {random.choice(nouns)}"


def main():
    print("\n✨ Constellation Dreamer ✨\n")
    print("Gazing into the cosmic canvas...\n")
    
    time.sleep(1)
    
    dreamer = ConstellationDreamer(width=70, height=20)
    
    dreamer.birth_stars(count=60)
    
    connections = dreamer.find_constellation_patterns(max_distance=12)
    
    dreamer.draw_constellation_lines(connections)
    
    if random.random() > 0.5:
        dreamer.add_shooting_star()
    
    print(dreamer.render())
    
    constellation_name = dreamer.whisper_constellation_name()
    print(f"\n🌙 Tonight's constellation: {constellation_name}")
    print(f"✧ {len(dreamer.stars)} stars witnessed")
    print(f"✧ {len(connections)} celestial bonds formed\n")


if __name__ == "__main__":
    main()
