class AstronomyLogic {
  static async getGeoLocation() {
    try {
      const response = await fetch("https://ip-api.com/json/");
      const data = await response.json();
      if (data.status === "success") {
        return {
          lat: data.lat,
          lon: data.lon,
          city: data.city,
          country: data.country,
        };
      }
    } catch (e) {
      console.error("Geolocation failed", e);
    }
    return { lat: 27.7172, lon: 85.324, city: "Kathmandu", country: "Nepal" };
  }

  static getMoonPhase() {
    const now = new Date();
    const knownNewMoon = new Date(2000, 0, 6, 18, 14);
    const lunarCycle = 29.53058867;

    const daysSince = (now - knownNewMoon) / (1000 * 60 * 60 * 24);
    const phasePosition = (daysSince % lunarCycle) / lunarCycle;

    const phases = [
      { start: 0.0, end: 0.033, name: "New Moon", class: "phase-new" },
      {
        start: 0.033,
        end: 0.216,
        name: "Waxing Crescent",
        class: "phase-waxing-crescent",
      },
      {
        start: 0.216,
        end: 0.283,
        name: "First Quarter",
        class: "phase-first-quarter",
      },
      {
        start: 0.283,
        end: 0.466,
        name: "Waxing Gibbous",
        class: "phase-waxing-gibbous",
      },
      { start: 0.466, end: 0.533, name: "Full Moon", class: "phase-full" },
      {
        start: 0.533,
        end: 0.716,
        name: "Waning Gibbous",
        class: "phase-waning-gibbous",
      },
      {
        start: 0.716,
        end: 0.783,
        name: "Last Quarter",
        class: "phase-last-quarter",
      },
      {
        start: 0.783,
        end: 0.967,
        name: "Waning Crescent",
        class: "phase-waning-crescent",
      },
      { start: 0.967, end: 1.0, name: "New Moon", class: "phase-new" },
    ];

    const match = phases.find(
      (p) => phasePosition >= p.start && phasePosition < p.end,
    );
    return {
      ...match,
      illumination: Math.round(
        phasePosition < 0.5 ? phasePosition * 200 : (1 - phasePosition) * 200,
      ),
    };
  }

  static getVisibleConstellations(lat, month) {
    const catalogs = {
      north: [
        "Orion",
        "Taurus",
        "Gemini",
        "Ursa Major",
        "Cassiopeia",
        "Andromeda",
        "Leo",
        "Cygnus",
        "Lyra",
        "Aquila",
      ],
      south: [
        "Crux",
        "Centaurus",
        "Scorpius",
        "Sagittarius",
        "Carina",
        "Vela",
        "Puppis",
        "Pavo",
        "Grus",
        "Phoenix",
      ],
    };
    return lat > 0 ? catalogs.north : catalogs.south;
  }

  static getBrightStars(constellations) {
    const stars = {
      Orion: ["Betelgeuse", "Rigel", "Bellatrix"],
      Taurus: ["Aldebaran"],
      Scorpius: ["Antares", "Shaula"],
      Lyra: ["Vega"],
      Aquila: ["Altair"],
      Cygnus: ["Deneb"],
      Crux: ["Acrux"],
      "Canis Major": ["Sirius"],
      "Ursa Major": ["Dubhe", "Alioth"],
    };
    let visible = [];
    constellations.forEach((c) => {
      if (stars[c]) visible.push(...stars[c]);
    });
    return [...new Set(visible)].slice(0, 12);
  }
}

class SkyRenderer {
  constructor(canvasId) {
    this.canvas = document.getElementById(canvasId);
    this.ctx = this.canvas.getContext("2d", { alpha: false }); // Performance hint
    this.stars = [];
    this.mouse = { x: 0, y: 0, active: false };
    this.parallax = { x: 0, y: 0 };
    this.lastTime = 0;
    this.resize();
    this.initEvents();
    window.addEventListener("resize", () => this.resize());
  }

  initEvents() {
    const zone = document.getElementById("interactiveZone");
    let ticking = false;

    zone.addEventListener("mousemove", (e) => {
      if (!ticking) {
        window.requestAnimationFrame(() => {
          const rect = zone.getBoundingClientRect();
          this.mouse.x = e.clientX - rect.left;
          this.mouse.y = e.clientY - rect.top;
          this.mouse.active = true;

          this.parallax.x = (this.mouse.x - rect.width / 2) * 0.05;
          this.parallax.y = (this.mouse.y - rect.height / 2) * 0.05;
          ticking = false;
        });
        ticking = true;
      }
    });

    zone.addEventListener("mouseleave", () => {
      this.mouse.active = false;
    });
  }

  resize() {
    const dpr = window.devicePixelRatio || 1;
    this.canvas.width = this.canvas.offsetWidth * dpr;
    this.canvas.height = this.canvas.offsetHeight * dpr;
    this.ctx.scale(dpr, dpr);
    this.width = this.canvas.offsetWidth;
    this.height = this.canvas.offsetHeight;
    this.initStars();
  }

  initStars() {
    this.stars = [];
    for (let i = 0; i < 150; i++) {
      // Slightly reduced count for butter-smoothness
      const layer = Math.random() * 0.8 + 0.2;
      this.stars.push({
        baseX: Math.random() * this.width,
        baseY: Math.random() * this.height,
        x: 0,
        y: 0,
        size: layer * 1.2,
        layer: layer,
        opacity: Math.random(),
        twinkle: Math.random() * 0.01 + 0.005,
        color: layer > 0.8 ? "#00f2ff" : "#ffffff",
      });
    }
  }

  draw(timestamp) {
    // Clear with opaque black for better performance
    this.ctx.fillStyle = "#000";
    this.ctx.fillRect(0, 0, this.width, this.height);

    const connectionLimit = 55; // Proximity threshold
    const mouseRadius = 100;

    // Update positions and draw stars
    this.ctx.beginPath();
    this.ctx.strokeStyle = "rgba(0, 242, 255, 0.04)";
    this.ctx.lineWidth = 0.5;

    for (let i = 0; i < this.stars.length; i++) {
      const star = this.stars[i];

      // Optimize parallax calculation
      star.x = star.baseX - this.parallax.x * star.layer;
      star.y = star.baseY - this.parallax.y * star.layer;

      if (this.mouse.active) {
        const dx = star.x - this.mouse.x;
        const dy = star.y - this.mouse.y;
        const distSq = dx * dx + dy * dy; // Use squared distance to avoid sqrt

        if (distSq < mouseRadius * mouseRadius) {
          const dist = Math.sqrt(distSq);
          const force = (mouseRadius - dist) / mouseRadius;
          star.x += dx * force * 0.15;
          star.y += dy * force * 0.15;
        }
      }

      // Draw connections with limited scope to prevent O(N^2) lag
      // Only check a subset of stars for connections (Temporal optimization)
      const checkStep = 2;
      for (let j = i + 1; j < this.stars.length; j += checkStep) {
        const star2 = this.stars[j];
        if (star.layer > 0.4) {
          const dx = star.x - (star2.baseX - this.parallax.x * star2.layer);
          const dy = star.y - (star2.baseY - this.parallax.y * star2.layer);
          if (
            Math.abs(dx) < connectionLimit &&
            Math.abs(dy) < connectionLimit
          ) {
            this.ctx.moveTo(star.x, star.y);
            this.ctx.lineTo(star.x - dx, star.y - dy);
          }
        }
      }
    }
    this.ctx.stroke();

    // Batch draw stars
    for (let i = 0; i < this.stars.length; i++) {
      const star = this.stars[i];
      star.opacity += star.twinkle;
      if (star.opacity > 1 || star.opacity < 0.2) star.twinkle *= -1;

      this.ctx.fillStyle = star.color;
      this.ctx.globalAlpha = star.opacity * star.layer;
      this.ctx.beginPath();
      this.ctx.arc(star.x, star.y, star.size, 0, Math.PI * 2);
      this.ctx.fill();
    }
    this.ctx.globalAlpha = 1;

    requestAnimationFrame((t) => this.draw(t));
  }
}

class AppController {
  constructor() {
    this.renderer = null;
  }

  async geocode(query) {
    try {
      const response = await fetch(
        `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(query)}&limit=1`,
      );
      const data = await response.json();
      if (data && data.length > 0) {
        return {
          lat: parseFloat(data[0].lat),
          lon: parseFloat(data[0].lon),
          city: data[0].display_name.split(",")[0],
          country: data[0].display_name.split(",").pop().trim(),
        };
      }
    } catch (e) {
      console.error("Geocoding failed", e);
    }
    return null;
  }

  async updateSky(geoData) {
    const geo = geoData || (await AstronomyLogic.getGeoLocation());
    const moon = AstronomyLogic.getMoonPhase();
    const constellations = AstronomyLogic.getVisibleConstellations(
      geo.lat,
      new Date().getMonth() + 1,
    );
    const brightStars = AstronomyLogic.getBrightStars(constellations);

    // Update UI
    document.getElementById("locationName").textContent =
      `${geo.city.toUpperCase()}, ${geo.country.toUpperCase()}`;
    document.getElementById("lat").textContent = `${geo.lat.toFixed(4)} N`;
    document.getElementById("lon").textContent = `${geo.lon.toFixed(4)} E`;

    document.getElementById("phaseName").textContent = moon.name.toUpperCase();
    document.getElementById("illumination").textContent =
      `${moon.illumination}% INTENSITY`;

    // Update CSS Moon
    const moonEl = document.getElementById("moonIcon");
    moonEl.className = "moon-css " + moon.class;

    // Refresh Lists
    const list = document.getElementById("constellationList");
    list.innerHTML = "";
    constellations.forEach((c) => {
      const li = document.createElement("li");
      li.textContent = c.toUpperCase();
      list.appendChild(li);
    });

    const starContainer = document.getElementById("starList");
    starContainer.innerHTML = "";
    brightStars.forEach((s) => {
      const span = document.createElement("span");
      span.className = "star-pill";
      span.textContent = s.toUpperCase();
      starContainer.appendChild(span);
    });

    if (this.renderer) {
      this.renderer.initStars();
    }
  }

  async init() {
    this.renderer = new SkyRenderer("starCanvas");
    this.renderer.draw();

    await this.updateSky();

    setInterval(() => {
      document.getElementById("localTime").textContent =
        `SYSTEM_TIME: ${new Date().toLocaleTimeString("en-US", { hour12: false })}`;
    }, 1000);

    const searchInput = document.getElementById("locationSearch");
    const searchBtn = document.getElementById("searchBtn");

    const handleSearch = async () => {
      const query = searchInput.value.trim();
      if (!query) return;

      searchBtn.innerHTML = '<span class="pulse"></span>';
      const geoData = await this.geocode(query);

      if (geoData) {
        await this.updateSky(geoData);
        searchInput.value = "";
      } else {
        alert("GEODATA NOT FOUND.");
      }
      searchBtn.innerHTML =
        '<svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>';
    };

    searchBtn.addEventListener("click", handleSearch);
    searchInput.addEventListener("keypress", (e) => {
      if (e.key === "Enter") handleSearch();
    });
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const app = new AppController();
  app.init();
});
