import requests
import random
import math
import time
from datetime import datetime
from dataclasses import dataclass
from typing import List, Tuple, Optional


@dataclass
class Star:
    x: float
    y: float
    brightness: int
    name: Optional[str] = None
    magnitude: Optional[float] = None


@dataclass
class CelestialData:
    location: str
    latitude: float
    longitude: float
    local_time: str
    moon_phase: str
    moon_illumination: float
    visible_constellations: List[str]
    bright_stars: List[dict]


class AstronomyDataFetcher:
    def __init__(self):
        self.location_data = None
        
    def get_location_from_ip(self) -> Tuple[float, float, str]:
        try:
            response = requests.get('http://ip-api.com/json/', timeout=5)
            data = response.json()
            
            if data['status'] == 'success':
                return (
                    data['lat'],
                    data['lon'],
                    f"{data['city']}, {data['country']}"
                )
        except:
            pass
        
        return (27.7172, 85.3240, "Kathmandu, Nepal")
    
    def calculate_moon_phase(self) -> Tuple[str, float]:
        now = datetime.now()
        
        known_new_moon = datetime(2000, 1, 6, 18, 14)
        lunar_cycle = 29.53058867
        
        days_since = (now - known_new_moon).total_seconds() / 86400
        phase_position = (days_since % lunar_cycle) / lunar_cycle
        
        phases = [
            (0.0, 0.033, "🌑 New Moon", 0),
            (0.033, 0.216, "🌒 Waxing Crescent", phase_position * 100),
            (0.216, 0.283, "🌓 First Quarter", 50),
            (0.283, 0.466, "🌔 Waxing Gibbous", 50 + (phase_position - 0.283) * 273),
            (0.466, 0.533, "🌕 Full Moon", 100),
            (0.533, 0.716, "🌖 Waning Gibbous", 100 - (phase_position - 0.533) * 273),
            (0.716, 0.783, "🌗 Last Quarter", 50),
            (0.783, 0.967, "🌘 Waning Crescent", 50 - (phase_position - 0.783) * 273),
            (0.967, 1.0, "🌑 New Moon", 0)
        ]
        
        for start, end, name, illum in phases:
            if start <= phase_position < end:
                if isinstance(illum, (int, float)):
                    return name, illum
                return name, illum
        
        return "🌑 New Moon", 0
    
    def get_visible_constellations(self, latitude: float, month: int) -> List[str]:
        northern_constellations = {
            1: ["Orion", "Taurus", "Gemini", "Auriga", "Canis Major", "Canis Minor"],
            2: ["Orion", "Gemini", "Cancer", "Canis Major", "Hydra"],
            3: ["Leo", "Cancer", "Ursa Major", "Hydra", "Virgo"],
            4: ["Leo", "Virgo", "Ursa Major", "Boötes", "Corvus"],
            5: ["Virgo", "Boötes", "Libra", "Ursa Major", "Hercules"],
            6: ["Scorpius", "Libra", "Hercules", "Ophiuchus", "Sagittarius"],
            7: ["Scorpius", "Sagittarius", "Aquila", "Lyra", "Cygnus"],
            8: ["Sagittarius", "Aquila", "Cygnus", "Lyra", "Capricornus"],
            9: ["Aquarius", "Capricornus", "Pegasus", "Cygnus", "Aquila"],
            10: ["Pegasus", "Aquarius", "Pisces", "Andromeda", "Cetus"],
            11: ["Andromeda", "Pisces", "Aries", "Pegasus", "Taurus"],
            12: ["Taurus", "Orion", "Aries", "Perseus", "Auriga"]
        }
        
        southern_constellations = {
            1: ["Orion", "Canis Major", "Puppis", "Vela", "Carina"],
            2: ["Canis Major", "Vela", "Carina", "Crux", "Centaurus"],
            3: ["Crux", "Centaurus", "Hydra", "Corvus", "Virgo"],
            4: ["Crux", "Centaurus", "Virgo", "Corvus", "Libra"],
            5: ["Scorpius", "Centaurus", "Lupus", "Libra", "Ophiuchus"],
            6: ["Scorpius", "Sagittarius", "Lupus", "Ara", "Corona Australis"],
            7: ["Sagittarius", "Scorpius", "Capricornus", "Aquila", "Pavo"],
            8: ["Capricornus", "Aquarius", "Piscis Austrinus", "Grus", "Phoenix"],
            9: ["Aquarius", "Piscis Austrinus", "Phoenix", "Tucana", "Eridanus"],
            10: ["Pegasus", "Aquarius", "Phoenix", "Eridanus", "Cetus"],
            11: ["Eridanus", "Cetus", "Fornax", "Phoenix", "Taurus"],
            12: ["Orion", "Eridanus", "Taurus", "Lepus", "Columba"]
        }
        
        if latitude > 0:
            return northern_constellations.get(month, ["Ursa Major", "Cassiopeia"])
        else:
            return southern_constellations.get(month, ["Crux", "Centaurus"])
    
    def get_bright_stars(self, constellations: List[str]) -> List[dict]:
        star_catalog = {
            "Orion": [
                {"name": "Betelgeuse", "magnitude": 0.5, "color": "red"},
                {"name": "Rigel", "magnitude": 0.1, "color": "blue"},
                {"name": "Bellatrix", "magnitude": 1.6, "color": "blue"}
            ],
            "Canis Major": [
                {"name": "Sirius", "magnitude": -1.46, "color": "white"},
                {"name": "Adhara", "magnitude": 1.5, "color": "blue"}
            ],
            "Ursa Major": [
                {"name": "Dubhe", "magnitude": 1.8, "color": "orange"},
                {"name": "Alioth", "magnitude": 1.8, "color": "white"}
            ],
            "Scorpius": [
                {"name": "Antares", "magnitude": 1.0, "color": "red"},
                {"name": "Shaula", "magnitude": 1.6, "color": "blue"}
            ],
            "Lyra": [
                {"name": "Vega", "magnitude": 0.0, "color": "blue"}
            ],
            "Aquila": [
                {"name": "Altair", "magnitude": 0.8, "color": "white"}
            ],
            "Cygnus": [
                {"name": "Deneb", "magnitude": 1.2, "color": "white"}
            ],
            "Taurus": [
                {"name": "Aldebaran", "magnitude": 0.9, "color": "orange"}
            ],
            "Crux": [
                {"name": "Acrux", "magnitude": 0.8, "color": "blue"}
            ]
        }
        
        stars = []
        for constellation in constellations:
            if constellation in star_catalog:
                stars.extend(star_catalog[constellation])
        
        return stars[:10]
    
    def fetch_celestial_data(self) -> CelestialData:
        print("🌍 Detecting your location...")
        lat, lon, location = self.get_location_from_ip()
        
        print("🌙 Calculating lunar phase...")
        moon_phase, moon_illum = self.calculate_moon_phase()
        
        now = datetime.now()
        month = now.month
        
        print("⭐ Identifying visible constellations...")
        constellations = self.get_visible_constellations(lat, month)
        
        bright_stars = self.get_bright_stars(constellations)
        
        return CelestialData(
            location=location,
            latitude=lat,
            longitude=lon,
            local_time=now.strftime("%Y-%m-%d %H:%M:%S"),
            moon_phase=moon_phase,
            moon_illumination=moon_illum,
            visible_constellations=constellations,
            bright_stars=bright_stars
        )


class RealtimeConstellationDreamer:
    def __init__(self, width=80, height=24, celestial_data: CelestialData = None):
        self.width = width
        self.height = height
        self.canvas = [[' ' for _ in range(width)] for _ in range(height)]
        self.stars = []
        self.celestial_data = celestial_data
        
    def birth_stars_from_data(self):
        brightness_map = {
            'red': ['●', '✦'],
            'blue': ['★', '✧'],
            'white': ['○', '✦'],
            'orange': ['●', '○']
        }
        
        all_symbols = ['·', '∘', '○', '●', '✦', '✧', '★']
        
        if self.celestial_data and self.celestial_data.bright_stars:
            for star_data in self.celestial_data.bright_stars:
                x = random.uniform(5, self.width - 5)
                y = random.uniform(2, self.height - 2)
                
                color = star_data.get('color', 'white')
                symbols = brightness_map.get(color, all_symbols)
                brightness_idx = len(symbols) - 1
                
                star = Star(x, y, brightness_idx, star_data['name'], star_data['magnitude'])
                self.stars.append(star)
                
                canvas_x, canvas_y = int(x), int(y)
                if 0 <= canvas_x < self.width and 0 <= canvas_y < self.height:
                    self.canvas[canvas_y][canvas_x] = symbols[brightness_idx]
        
        faint_star_count = 40
        for _ in range(faint_star_count):
            x = random.uniform(0, self.width - 1)
            y = random.uniform(0, self.height - 1)
            brightness = random.randint(0, len(all_symbols) - 3)
            
            star = Star(x, y, brightness)
            self.stars.append(star)
            
            canvas_x, canvas_y = int(x), int(y)
            if 0 <= canvas_x < self.width and 0 <= canvas_y < self.height:
                if self.canvas[canvas_y][canvas_x] == ' ':
                    self.canvas[canvas_y][canvas_x] = all_symbols[brightness]
    
    def find_constellation_patterns(self, max_distance=15):
        connections = []
        
        for i, star1 in enumerate(self.stars):
            for j, star2 in enumerate(self.stars[i+1:], i+1):
                distance = math.sqrt((star1.x - star2.x)**2 + (star1.y - star2.y)**2)
                
                both_named = star1.name and star2.name
                
                if both_named and distance < max_distance * 1.5:
                    connections.append((star1, star2))
                elif distance < max_distance and random.random() > 0.75:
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
    
    def add_meteor_shower(self):
        if random.random() > 0.6:
            y = random.randint(2, self.height - 3)
            start_x = random.randint(self.width - 15, self.width - 5)
            
            for i, x in enumerate(range(start_x, min(start_x + 8, self.width))):
                if 0 <= y < self.height and 0 <= x < self.width:
                    if self.canvas[y][x] == ' ':
                        symbols = ['~', '≈', '∼']
                        self.canvas[y][x] = symbols[i % len(symbols)]
    
    def render(self):
        sky = []
        border = '═' * self.width
        
        sky.append(f"╔{border}╗")
        
        for row in self.canvas:
            sky.append(f"║{''.join(row)}║")
        
        sky.append(f"╚{border}╝")
        
        return '\n'.join(sky)


def main():
    print("\n✨ Real-Time Constellation Dreamer ✨\n")
    print("Connecting to the cosmos...\n")
    
    fetcher = AstronomyDataFetcher()
    
    try:
        celestial_data = fetcher.fetch_celestial_data()
        
        print(f"\n{'─' * 70}")
        print(f"📍 Location: {celestial_data.location}")
        print(f"🕐 Local Time: {celestial_data.local_time}")
        print(f"{celestial_data.moon_phase} ({celestial_data.moon_illumination:.1f}% illuminated)")
        print(f"{'─' * 70}\n")
        
        time.sleep(0.5)
        
        print("Rendering tonight's sky...\n")
        time.sleep(1)
        
        dreamer = RealtimeConstellationDreamer(width=70, height=20, celestial_data=celestial_data)
        
        dreamer.birth_stars_from_data()
        
        connections = dreamer.find_constellation_patterns(max_distance=12)
        
        dreamer.draw_constellation_lines(connections)
        
        dreamer.add_meteor_shower()
        
        print(dreamer.render())
        
        print(f"\n🌌 Visible Constellations Tonight:")
        for i, constellation in enumerate(celestial_data.visible_constellations, 1):
            print(f"   {i}. {constellation}")
        
        if celestial_data.bright_stars:
            print(f"\n⭐ Brightest Stars Visible:")
            for star in celestial_data.bright_stars[:5]:
                print(f"   • {star['name']} (magnitude {star['magnitude']})")
        
        print(f"\n✧ {len(dreamer.stars)} stars rendered")
        print(f"✧ {len(connections)} celestial connections formed")
        print(f"\n{'─' * 70}\n")
        
    except Exception as e:
        print(f"⚠️  Could not fetch real-time data: {e}")
        print("Falling back to artistic mode...\n")
        
        dreamer = RealtimeConstellationDreamer(width=70, height=20)
        dreamer.birth_stars_from_data()
        connections = dreamer.find_constellation_patterns()
        dreamer.draw_constellation_lines(connections)
        print(dreamer.render())


if __name__ == "__main__":
    main()
