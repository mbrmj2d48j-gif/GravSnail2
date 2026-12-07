import tkinter as tk
import math, random, time


class Game2:
    PULSE_CD = 4.0
    PULSE_R = 180
    STAGE_TARGETS = (5, 7, 8)

    COLLECT_MSGS = {
        "dust": [
            "Dust acquired. The void is impressed.",
            "That dust was judging you. Now it's yours.",
            "Nutty. More.",
            "Tiny treasure. Big void."
        ],
        "ember": [
            "Heavy ember. Your mass is a flex.",
            "You carried that like a black hole with manners.",
            "Dense dust, dense respect.",
            "The ember felt important. It was."
        ],
        "jerk": [
            "Jerk dust! The comets just got opinions.",
            "You ate the drama. Bold.",
            "That dust was a liability. Delicious.",
            "Jerkiness incoming. Run, snail."
        ]
    }

    NEAR_MSGS = [
        "Close. Your mass choices are a lifestyle.",
        "The comet is taking notes.",
        "Dramatic. Very dramatic.",
        "It liked that. Do not make it a habit.",
        "Near miss. The union is watching."
    ]

    HIT_MSGS = [
        "A Jerk Comet touched you. It says you're 'a lot.'",
        "Bonked. The comet filed a grievance.",
        "Ouch. That was a personal attack.",
        "The void is less tidy now."
    ]

    SHIELD_MSGS = [
        "Shield took the hit. Very bureaucratic.",
        "Your shield unionized against the comet.",
        "Protected. The comet is furious about paperwork.",
        "Shield: 1, Jerk Comet: 0."
    ]

    GIFT_MSGS = {
        "shield": [
            "Shield acquired. Standards are high.",
            "A bubble of dignity appears."
        ],
        "slow": [
            "Time slows. The comets feel it in their tails.",
            "Slow zone. Breathe, snail."
        ]
    }

    STAGE_MSGS = {
        1: "Stage 1: Pull dust. Don't be a magnet for drama.",
        2: "Stage 2: The comets unionized.",
        3: "Stage 3: The Grand Jerk Comet arrives with HR."
    }

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Grav Snail 2: Comet Union")
        self.W, self.H = 900, 560
        self.cv = tk.Canvas(self.root, width=self.W, height=self.H, bg="#05060f", highlightthickness=0)
        self.cv.pack()

        self.stars = [
            (random.randint(8, self.W - 8), random.randint(8, self.H - 8),
             random.uniform(1.5, 4.5), random.uniform(0, 6.28))
            for _ in range(120)
        ]

        self.mx, self.my = self.W / 2, self.H / 2
        self.keys = set()
        self.t = 0.0
        self.last = time.time()

        self.state = "title"
        self.paused = False
        self.msg = ""
        self.msg_t = 0.0
        self.near_cd = 0.0

        self.score = 0
        self.high_score = 0
        self.lives = 3
        self.stage = 1
        self.collected = 0
        self.target = self.STAGE_TARGETS[0]

        self.px, self.py = self.W / 2, self.H / 2
        self.vx = self.vy = 0.0
        self.mass = 1.0

        self.dust = []
        self.comets = []
        self.sparks = []
        self.gifts = []
        self.particles = []
        self.rings = []

        self.pulse_cd = 0.0
        self.invuln = 0.0
        self.shield_t = 0.0
        self.slow_t = 0.0
        self.jerk_t = 0.0
        self.gift_cd = 8.0

        self.history = [(self.t, self.px, self.py)]

        self.cv.bind("<Motion>", self.on_mouse)
        self.root.bind("<Key>", self.key_press)
        self.root.bind("<KeyRelease>", self.key_release)
        self.root.bind("<Button-1>", self.on_click)
        self.root.focus_set()
        self.tick()

    def on_mouse(self, e):
        self.mx = max(0, min(self.W, e.x))
        self.my = max(0, min(self.H, e.y))

    def on_click(self, e):
        if self.state != "playing":
            self.start_new_game()

    def key_press(self, e):
        k = e.keysym.lower()

        if k in ("return", "space"):
            if self.state != "playing":
                self.start_new_game()
                return
        elif k == "p" and self.state == "playing":
            self.paused = not self.paused
            self.show("Paused. The comets are waiting, smugly." if self.paused else "Resumed.")
        elif k == "escape":
            self.root.destroy()
            return
        elif k == "e" and self.state == "playing" and not self.paused:
            self.do_pulse()

        self.keys.add(k)

    def key_release(self, e):
        self.keys.discard(e.keysym.lower())

    def show(self, msg):
        self.msg = msg
        self.msg_t = 3.0

    def start_new_game(self):
        self.score = 0
        self.lives = 3
        self.stage = 1
        self.collected = 0
        self.target = self.STAGE_TARGETS[0]

        self.px, self.py = self.W / 2, self.H / 2
        self.vx = self.vy = 0.0
        self.mass = 1.0

        self.dust = []
        self.comets = []
        self.sparks = []
        self.gifts = []
        self.particles = []
        self.rings = []

        self.pulse_cd = 0.0
        self.invuln = 2.0
        self.shield_t = 0.0
        self.slow_t = 0.0
        self.jerk_t = 0.0
        self.gift_cd = 8.0

        self.history = [(self.t, self.px, self.py)]

        for _ in range(self.target):
            self.spawn_dust()
        self.spawn_comets(2, 135)

        self.state = "playing"
        self.paused = False
        self.show(self.STAGE_MSGS[1])

    def spawn_dust(self):
        x, y = random.randint(50, self.W - 50), random.randint(70, self.H - 40)
        for _ in range(30):
            x = random.randint(50, self.W - 50)
            y = random.randint(70, self.H - 40)
            if math.hypot(x - self.px, y - self.py) > 90:
                break

        roll = random.random()
        if self.stage == 3:
            if roll < 0.52:
                dtype = "dust"
            elif roll < 0.82:
                dtype = "ember"
            else:
                dtype = "jerk"
        else:
            if roll < 0.62:
                dtype = "dust"
            elif roll < 0.85:
                dtype = "ember"
            else:
                dtype = "jerk"

        self.dust.append({
            "x": x,
            "y": y,
            "vx": random.uniform(-18, 18),
            "vy": random.uniform(-18, 18),
            "ph": random.uniform(0, 6.28),
            "type": dtype
        })

    def spawn_comets(self, n, speed):
        self.comets = []
        for i in range(n):
            x = random.choice([35, self.W - 35])
            y = random.randint(70, self.H - 50)
            if math.hypot(x - self.px, y - self.py) < 160:
                x = self.W - x

            self.comets.append({
                "x": x,
                "y": y,
                "vx": 0.0,
                "vy": 0.0,
                "t": random.uniform(0, 10),
                "ph": i * 2.4,
                "speed": speed + random.randint(-8, 22),
                "r": 6,
                "boss": False,
                "stun": 0.0
            })

    def spawn_boss(self):
        self.comets = []

        if self.px < self.W / 2:
            x = self.W - 70
        else:
            x = 70
        y = self.H / 2

        boss = {
            "x": x,
            "y": y,
            "vx": 0.0,
            "vy": 0.0,
            "t": random.uniform(0, 10),
            "ph": 0.0,
            "speed": 95,
            "r": 14,
            "boss": True,
            "stun": 0.0,
            "spark_cd": 2.0
        }
        self.comets.append(boss)

        for i in range(2):
            x = random.choice([35, self.W - 35])
            y = random.randint(70, self.H - 50)
            if math.hypot(x - self.px, y - self.py) < 160:
                x = self.W - x

            self.comets.append({
                "x": x,
                "y": y,
                "vx": 0.0,
                "vy": 0.0,
                "t": random.uniform(0, 10),
                "ph": random.uniform(0, 6.28),
                "speed": 175 + random.randint(-8, 22),
                "r": 6,
                "boss": False,
                "stun": 0.0
            })

    def spawn_gift(self):
        typ = random.choice(["shield", "slow"])
        x = random.choice([20, self.W - 20])
        y = random.randint(70, self.H - 40)

        if math.hypot(x - self.px, y - self.py) < 120:
            x = self.W - x

        self.gifts.append({
            "x": x,
            "y": y,
            "vx": random.uniform(-30, 30),
            "vy": random.uniform(-30, 30),
            "r": 8,
            "life": 12.0,
            "type": typ
        })

    def spawn_sparks(self, c):
        base_ang = math.atan2(self.py - c["y"], self.px - c["x"])
        n = 3 + (1 if self.jerk_t > 0 else 0) + random.randint(0, 1)
        speed = 175 * (0.62 if self.slow_t > 0 else 1.0) * (1.1 if self.jerk_t > 0 else 1.0)

        for _ in range(n):
            ang = base_ang + random.uniform(-0.55, 0.55)
            self.sparks.append({
                "x": c["x"],
                "y": c["y"],
                "vx": math.cos(ang) * speed,
                "vy": math.sin(ang) * speed,
                "life": 2.2,
                "r": 4
            })

    def add_particles(self, x, y, color, n=12, speed=140):
        if len(self.particles) > 260:
            self.particles = self.particles[-120:]

        for _ in range(n):
            ang = random.uniform(0, 6.28)
            sp = random.uniform(30, speed)
            life = random.uniform(0.35, 0.75)
            self.particles.append({
                "x": x,
                "y": y,
                "vx": math.cos(ang) * sp,
                "vy": math.sin(ang) * sp,
                "life": life,
                "max_life": life,
                "color": color,
                "size": random.uniform(1.5, 3.5)
            })

    def collect_dust(self, du):
        self.collected += 1

        base = {"dust": 10, "ember": 25, "jerk": 40}[du["type"]]
        if du["type"] == "ember" and self.mass > 1.25:
            base += 15
        if du["type"] == "jerk":
            self.jerk_t = max(self.jerk_t, 3.0)

        self.score += base
        color = {"dust": "#ffd76a", "ember": "#7de0ff", "jerk": "#ff6bea"}[du["type"]]
        self.add_particles(du["x"], du["y"], color, 14, 150)
        self.show(random.choice(self.COLLECT_MSGS[du["type"]]))

    def collect_gift(self, g):
        if g["type"] == "shield":
            self.shield_t = 6.0
            msg = random.choice(self.GIFT_MSGS["shield"])
            color = "#7dff8a"
        else:
            self.slow_t = 3.5
            msg = random.choice(self.GIFT_MSGS["slow"])
            color = "#c58aff"

        self.score += 20
        self.add_particles(g["x"], g["y"], color, 16, 170)
        self.show(msg)

    def hit_player(self, sx, sy):
        if self.invuln > 0:
            return

        dx, dy = self.px - sx, self.py - sy
        d = math.hypot(dx, dy) or 1.0

        if self.shield_t > 0:
            self.shield_t = 0.0
            self.invuln = 1.6
            self.vx += dx / d * 240
            self.vy += dy / d * 240
            self.add_particles(self.px, self.py, "#7dff8a", 18, 180)
            self.show(random.choice(self.SHIELD_MSGS))
            return

        self.lives -= 1
        self.invuln = 2.2
        self.vx = dx / d * 280
        self.vy = dy / d * 280
        self.score = max(0, self.score - 25)
        self.add_particles(self.px, self.py, "#ff5b6e", 24, 220)

        if self.lives <= 0:
            self.state = "over"
            self.high_score = max(self.high_score, self.score)
            self.show(random.choice(self.HIT_MSGS))
        else:
            self.show(random.choice(self.HIT_MSGS))

    def advance_stage(self):
        self.score += 100 * self.stage

        if self.stage >= 3:
            self.state = "win"
            self.high_score = max(self.high_score, self.score)
            self.show("You gardened the void. The Comet Union is filing a very long complaint.")
            return

        self.stage += 1
        self.collected = 0
        self.target = self.STAGE_TARGETS[self.stage - 1]

        self.dust = []
        for _ in range(self.target):
            self.spawn_dust()

        if self.stage == 2:
            self.spawn_comets(3, 165)
        elif self.stage == 3:
            self.spawn_boss()

        self.sparks = []
        self.gifts = []
        self.history = [(self.t, self.px, self.py)]
        self.invuln = max(self.invuln, 2.0)
        self.show(self.STAGE_MSGS[self.stage])

    def do_pulse(self):
        if self.state != "playing" or self.paused or self.pulse_cd > 0:
            return

        self.pulse_cd = self.PULSE_CD
        R = self.PULSE_R
        pr = 6 + self.mass * 5

        self.rings.append({
            "x": self.px,
            "y": self.py,
            "start_r": pr,
            "max_r": R,
            "life": 0.45,
            "max_life": 0.45,
            "color": "#9be7ff"
        })

        for c in self.comets:
            dx = c["x"] - self.px
            dy = c["y"] - self.py
            d = math.hypot(dx, dy) or 1.0
            if d < R + c["r"]:
                imp = 330 * (1 - d / (R + c["r"])) + 120
                c["vx"] += dx / d * imp
                c["vy"] += dy / d * imp
                c["stun"] = max(c.get("stun", 0.0), 0.55)

        self.sparks = [s for s in self.sparks if math.hypot(s["x"] - self.px, s["y"] - self.py) > R + s["r"]]

        for i in range(len(self.dust) - 1, -1, -1):
            du = self.dust[i]
            d = math.hypot(du["x"] - self.px, du["y"] - self.py)
            if d < R + 8:
                self.collect_dust(du)
                del self.dust[i]

        if self.collected >= self.target:
            self.advance_stage()
            return

        for i in range(len(self.gifts) - 1, -1, -1):
            g = self.gifts[i]
            if math.hypot(g["x"] - self.px, g["y"] - self.py) < R + g["r"] + 4:
                self.collect_gift(g)
                del self.gifts[i]

        self.add_particles(self.px, self.py, "#9be7ff", 20, 180)

    def update(self, dt):
        self.pulse_cd = max(0.0, self.pulse_cd - dt)
        self.invuln = max(0.0, self.invuln - dt)
        self.shield_t = max(0.0, self.shield_t - dt)
        self.slow_t = max(0.0, self.slow_t - dt)
        self.jerk_t = max(0.0, self.jerk_t - dt)
        self.near_cd = max(0.0, self.near_cd - dt)

        self.gift_cd -= dt
        if self.gift_cd <= 0:
            if len(self.gifts) < 2:
                self.spawn_gift()
            self.gift_cd = random.uniform(7.0, 12.0)

        self.update_player(dt)

        if self.update_dust(dt):
            return
        self.update_gifts(dt)

        if self.update_comets(dt):
            return
        if self.update_sparks(dt):
            return

        self.update_particles(dt)

    def update_player(self, dt):
        if "w" in self.keys:
            self.mass += 1.4 * dt
        if "s" in self.keys:
            self.mass -= 1.4 * dt
        self.mass = max(0.35, min(2.5, self.mass))

        dx, dy = self.mx - self.px, self.my - self.py
        d = math.hypot(dx, dy)
        ax = ay = 0.0
        if d > 2:
            f = min(720, d * 4.6)
            ax, ay = dx / d * f, dy / d * f

        self.vx += ax * dt
        self.vy += ay * dt
        fr = max(0.0, 1.0 - 1.8 * dt)
        self.vx *= fr
        self.vy *= fr

        sp = math.hypot(self.vx, self.vy)
        if sp > 360:
            s = 360 / sp
            self.vx *= s
            self.vy *= s

        self.px += self.vx * dt
        self.py += self.vy * dt

        r = 6 + self.mass * 5
        if self.px < r:
            self.px, self.vx = r, abs(self.vx) * 0.82
        elif self.px > self.W - r:
            self.px, self.vx = self.W - r, -abs(self.vx) * 0.82

        if self.py < r:
            self.py, self.vy = r, abs(self.vy) * 0.82
        elif self.py > self.H - r:
            self.py, self.vy = self.H - r, -abs(self.vy) * 0.82

        self.history.append((self.t, self.px, self.py))
        while len(self.history) > 2 and self.t - self.history[0][0] > 0.55:
            self.history.pop(0)

    def update_dust(self, dt):
        pr = 6 + self.mass * 5

        for i in range(len(self.dust) - 1, -1, -1):
            du = self.dust[i]

            du["x"] += du["vx"] * dt
            du["y"] += du["vy"] * dt

            if du["x"] < 12:
                du["x"], du["vx"] = 12, abs(du["vx"])
            elif du["x"] > self.W - 12:
                du["x"], du["vx"] = self.W - 12, -abs(du["vx"])

            if du["y"] < 45:
                du["y"], du["vy"] = 45, abs(du["vy"])
            elif du["y"] > self.H - 12:
                du["y"], du["vy"] = self.H - 12, -abs(du["vy"])

            ddx, ddy = self.px - du["x"], self.py - du["y"]
            dd = math.hypot(ddx, ddy)

            pull = 0.0
            if du["type"] == "ember" and self.mass > 1.25:
                pull = 135 * (self.mass - 1.0) * (230 / max(dd, 30))
            elif du["type"] == "jerk" and self.mass < 0.9:
                pull = 165 * (0.9 - self.mass) * (230 / max(dd, 30))
            else:
                pull = 95 * max(0.0, self.mass - 1.0) * (230 / max(dd, 30))

            if dd > 4 and pull > 0:
                du["vx"] += ddx / dd * pull * dt
                du["vy"] += ddy / dd * pull * dt

            df = max(0.0, 1.0 - 1.5 * dt)
            du["vx"] *= df
            du["vy"] *= df

            if dd < pr + 7:
                self.collect_dust(du)
                del self.dust[i]

                if self.collected >= self.target:
                    self.advance_stage()
                    return True

        return False

    def update_gifts(self, dt):
        pr = 6 + self.mass * 5

        for i in range(len(self.gifts) - 1, -1, -1):
            g = self.gifts[i]

            g["x"] += g["vx"] * dt
            g["y"] += g["vy"] * dt
            g["life"] -= dt

            if g["life"] <= 0:
                del self.gifts[i]
                continue

            if g["x"] < 12:
                g["x"], g["vx"] = 12, abs(g["vx"])
            elif g["x"] > self.W - 12:
                g["x"], g["vx"] = self.W - 12, -abs(g["vx"])

            if g["y"] < 45:
                g["y"], g["vy"] = 45, abs(g["vy"])
            elif g["y"] > self.H - 12:
                g["y"], g["vy"] = self.H - 12, -abs(g["vy"])

            dd = math.hypot(self.px - g["x"], self.py - g["y"])
            if dd < pr + g["r"] + 4:
                self.collect_gift(g)
                del self.gifts[i]

    def update_comets(self, dt):
        pr = 6 + self.mass * 5
        slow_factor = 0.62 if self.slow_t > 0 else 1.0

        for c in self.comets:
            c["t"] += dt
            c["stun"] = max(0.0, c.get("stun", 0.0) - dt)

            speed = c["speed"] * slow_factor
            if self.jerk_t > 0:
                speed *= 1.18 + 0.06 * math.sin(self.t * 7)
            if c["boss"]:
                speed *= 1.05

            old = self.history[-20] if len(self.history) >= 20 else (0, self.px, self.py)

            wander_x = self.W / 2 + 260 * math.sin(c["t"] * 1.6 + c["ph"])
            wander_y = self.H / 2 + 160 * math.cos(c["t"] * 1.2 + c["ph"])

            if c["boss"]:
                if self.jerk_t > 0 or self.mass > 1.55:
                    aimx, aimy = self.px, self.py
                elif self.mass < 0.85:
                    aimx, aimy = old[1], old[2]
                else:
                    aimx, aimy = wander_x, wander_y
            else:
                if self.jerk_t > 0 and self.mass > 1.15:
                    aimx, aimy = self.px, self.py
                elif self.mass > 1.55:
                    aimx, aimy = self.px, self.py
                elif self.mass < 0.85:
                    aimx, aimy = old[1], old[2]
                else:
                    aimx, aimy = wander_x, wander_y

            adx, ady = aimx - c["x"], aimy - c["y"]
            ad = math.hypot(adx, ady) or 1.0
            des_x = adx / ad * speed
            des_y = ady / ad * speed

            gdx, gdy = self.px - c["x"], self.py - c["y"]
            gd = math.hypot(gdx, gdy)
            if gd > 1:
                g = 130 * self.mass * max(0.0, (260 - gd) / 260)
                if c["boss"]:
                    g *= 1.25
                if c["stun"] > 0:
                    g *= 0.15
                c["vx"] += gdx / gd * g * dt
                c["vy"] += gdy / gd * g * dt

            steer = min(1.0, 2.9 * dt)
            if c["stun"] > 0:
                steer *= 0.25

            c["vx"] += (des_x - c["vx"]) * steer
            c["vy"] += (des_y - c["vy"]) * steer

            c["x"] += c["vx"] * dt
            c["y"] += c["vy"] * dt

            if c["x"] < 12:
                c["x"], c["vx"] = 12, abs(c["vx"])
            elif c["x"] > self.W - 12:
                c["x"], c["vx"] = self.W - 12, -abs(c["vx"])

            if c["y"] < 45:
                c["y"], c["vy"] = 45, abs(c["vy"])
            elif c["y"] > self.H - 12:
                c["y"], c["vy"] = self.H - 12, -abs(c["vy"])

            cd = math.hypot(self.px - c["x"], self.py - c["y"])
            cr = c["r"]

            if cd < pr + cr + 1:
                self.hit_player(c["x"], c["y"])
                if self.state != "playing":
                    return True
            elif cd < pr + cr + 42 and self.near_cd <= 0:
                self.score += 5
                self.near_cd = 1.25
                self.show(random.choice(self.NEAR_MSGS))

            if c["boss"]:
                c["spark_cd"] = c.get("spark_cd", 2.0) - dt
                if c["spark_cd"] <= 0:
                    if cd < 340:
                        self.spawn_sparks(c)
                        c["spark_cd"] = max(1.5, 2.7 - self.jerk_t * 0.25)
                    else:
                        c["spark_cd"] = 0.6

        return False

    def update_sparks(self, dt):
        pr = 6 + self.mass * 5

        for i in range(len(self.sparks) - 1, -1, -1):
            s = self.sparks[i]

            s["x"] += s["vx"] * dt
            s["y"] += s["vy"] * dt
            s["life"] -= dt

            if (
                s["life"] <= 0
                or s["x"] < -20
                or s["x"] > self.W + 20
                or s["y"] < -20
                or s["y"] > self.H + 20
            ):
                del self.sparks[i]
                continue

            dd = math.hypot(self.px - s["x"], self.py - s["y"])
            if dd < pr + s["r"]:
                self.hit_player(s["x"], s["y"])
                if self.state != "playing":
                    return True

        return False

    def update_particles(self, dt):
        for i in range(len(self.particles) - 1, -1, -1):
            p = self.particles[i]
            p["life"] -= dt
            if p["life"] <= 0:
                del self.particles[i]
                continue

            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["vx"] *= 0.94
            p["vy"] *= 0.94

        for i in range(len(self.rings) - 1, -1, -1):
            self.rings[i]["life"] -= dt
            if self.rings[i]["life"] <= 0:
                del self.rings[i]

    def draw(self):
        cv = self.cv
        cv.delete("all")

        self.draw_stars()

        if self.state == "title":
            self.draw_title()
            return

        self.draw_trail()

        for g in self.gifts:
            self.draw_gift(g)

        for du in self.dust:
            self.draw_dust(du)

        for s in self.sparks:
            self.draw_spark(s)

        for c in self.comets:
            self.draw_comet(c)

        for rg in self.rings:
            self.draw_ring(rg)

        for p in self.particles:
            self.draw_particle(p)

        self.draw_player()
        self.draw_ui()

        if self.state != "playing":
            self.draw_end()

    def draw_stars(self):
        cv = self.cv
        for x, y, s, ph in self.stars:
            b = int(85 + 60 * math.sin(self.t * (s / 3) + ph))
            color = f"#{b // 4:02x}{b // 2:02x}{min(255, b):02x}"
            cv.create_oval(x - 1, y - 1, x + 1, y + 1, fill=color, outline="")

    def draw_title(self):
        cv = self.cv

        cv.create_text(self.W / 2, 120, fill="#ffffff", font=("Consolas", 42, "bold"), text="GRAV SNAIL 2")
        cv.create_text(self.W / 2, 160, fill="#ff9bea", font=("Consolas", 16, "bold"), text="Comet Union Strikes Back")

        lines = [
            "Mouse: steer the snail",
            "W / S: change mass",
            "E: gravity pulse (pushes comets, grabs dust)",
            "P: pause",
            "",
            "Collect dust. Avoid Jerk Comets.",
            "Jerk dust makes comets angrier for a few seconds.",
            "Stage 3 has a boss. Good luck."
        ]

        y = 210
        for line in lines:
            cv.create_text(self.W / 2, y, fill="#9fb3d8", font=("Consolas", 11), text=line)
            y += 18

        cv.create_text(self.W / 2, 400, fill="#ffe98a", font=("Consolas", 14, "bold"), text="Press Enter to start")

        if self.high_score > 0:
            cv.create_text(self.W / 2, self.H - 24, fill="#7d93b8", font=("Consolas", 10), text=f"High Score {self.high_score}")

    def draw_trail(self):
        cv = self.cv
        if len(self.history) < 2:
            return

        for i in range(1, len(self.history)):
            x1, y1 = self.history[i - 1][1], self.history[i - 1][2]
            x2, y2 = self.history[i][1], self.history[i][2]
            cv.create_line(x1, y1, x2, y2, fill="#4f6dff", width=2)

    def draw_gift(self, g):
        cv = self.cv
        color = "#7dff8a" if g["type"] == "shield" else "#c58aff"
        letter = "S" if g["type"] == "shield" else "Z"

        cv.create_polygon(
            g["x"], g["y"] - 9,
            g["x"] + 9, g["y"],
            g["x"], g["y"] + 9,
            g["x"] - 9, g["y"],
            fill="#0b1024",
            outline=color,
            width=2
        )
        cv.create_text(g["x"], g["y"], fill=color, font=("Consolas", 10, "bold"), text=letter)

    def draw_dust(self, du):
        cv = self.cv
        p = 3.2 + math.sin(self.t * 4 + du["ph"]) * 1.2

        colors = {
            "dust": ("#ffd76a", "#ff9f2e"),
            "ember": ("#7de0ff", "#2ea8ff"),
            "jerk": ("#ff6bea", "#c41fff")
        }
        fill, outline = colors[du["type"]]

        cv.create_oval(
            du["x"] - p, du["y"] - p,
            du["x"] + p, du["y"] + p,
            fill=fill,
            outline=outline
        )

    def draw_spark(self, s):
        cv = self.cv
        sp = math.hypot(s["vx"], s["vy"]) or 1.0
        tx = s["x"] - s["vx"] / sp * 10
        ty = s["y"] - s["vy"] / sp * 10

        cv.create_line(tx, ty, s["x"], s["y"], fill="#ff4df0", width=2)
        cv.create_oval(s["x"] - 3, s["y"] - 3, s["x"] + 3, s["y"] + 3, fill="#ff9bea", outline="#ff2fc4")

    def draw_comet(self, c):
        cv = self.cv
        cr = c["r"]
        sp = math.hypot(c["vx"], c["vy"]) or 1.0
        tail_len = 34 if c["boss"] else 18
        tx = c["x"] - c["vx"] / sp * tail_len
        ty = c["y"] - c["vy"] / sp * tail_len

        tail_color = "#ff2fa8" if c["boss"] else "#ff5bd6"
        body_fill = "#ff6ad4" if c["boss"] else "#ff9bea"

        cv.create_line(tx, ty, c["x"], c["y"], fill=tail_color, width=5 if c["boss"] else 3)
        cv.create_oval(
            c["x"] - cr, c["y"] - cr,
            c["x"] + cr, c["y"] + cr,
            fill=body_fill,
            outline="#ff2fc4",
            width=2
        )

        edx, edy = self.px - c["x"], self.py - c["y"]
        ed = math.hypot(edx, edy) or 1.0
        exo = edx / ed
        eyo = edy / ed

        eye_r = max(2.0, cr * 0.3)
        for ox in (-cr * 0.38, cr * 0.38):
            ex = c["x"] + ox
            ey = c["y"] - cr * 0.25

            cv.create_oval(ex - eye_r, ey - eye_r, ex + eye_r, ey + eye_r, fill="white", outline="#223")

            po = eye_r * 0.35
            cv.create_oval(
                ex - po + exo * po,
                ey - po + eyo * po,
                ex + po + exo * po,
                ey + po + eyo * po,
                fill="#111",
                outline=""
            )

        if c["boss"]:
            cv.create_line(
                c["x"] - cr * 0.65, c["y"] - cr * 0.75,
                c["x"] - cr * 0.15, c["y"] - cr * 0.5,
                fill="#223",
                width=2
            )
            cv.create_line(
                c["x"] + cr * 0.65, c["y"] - cr * 0.75,
                c["x"] + cr * 0.15, c["y"] - cr * 0.5,
                fill="#223",
                width=2
            )

    def draw_ring(self, rg):
        cv = self.cv
        progress = 1.0 - (rg["life"] / rg["max_life"])
        rad = rg["start_r"] + (rg["max_r"] - rg["start_r"]) * progress
        width = max(1, int(3 * (rg["life"] / rg["max_life"])))

        cv.create_oval(
            rg["x"] - rad, rg["y"] - rad,
            rg["x"] + rad, rg["y"] + rad,
            outline=rg["color"],
            width=width
        )

    def draw_particle(self, p):
        cv = self.cv
        a = max(0.0, min(1.0, p["life"] / p["max_life"]))
        size = max(0.5, p["size"] * a)

        cv.create_oval(
            p["x"] - size, p["y"] - size,
            p["x"] + size, p["y"] + size,
            fill=p["color"],
            outline=""
        )

    def draw_player(self):
        cv = self.cv
        r = 6 + self.mass * 5

        if self.invuln > 0 and int(self.t * 12) % 2 == 0:
            cv.create_oval(
                self.px - r, self.py - r,
                self.px + r, self.py + r,
                outline="#ffffff",
                width=1
            )
            return

        aura = "#ff5b6e" if self.mass > 1.55 else ("#5bd0ff" if self.mass < 0.85 else "#7dff8a")

        if self.shield_t > 0:
            sr = r + 7 + math.sin(self.t * 8) * 2
            cv.create_oval(
                self.px - sr, self.py - sr,
                self.px + sr, self.py + sr,
                outline="#7dff8a",
                width=3
            )

        cv.create_oval(
            self.px - r - 3, self.py - r - 3,
            self.px + r + 3, self.py + r + 3,
            outline=aura,
            width=2
        )
        cv.create_oval(
            self.px - r, self.py - r,
            self.px + r, self.py + r,
            fill="#e8f1ff",
            outline="#9bb8ff",
            width=2
        )

        edx, edy = self.mx - self.px, self.my - self.py
        ed = math.hypot(edx, edy) or 1.0
        exo, eyo = edx / ed * 2.4, edy / ed * 2.4

        for ox in (-r * 0.38, r * 0.38):
            ex = self.px + ox
            ey = self.py - r * 0.25
            cv.create_oval(ex - 4, ey - 4, ex + 4, ey + 4, fill="white", outline="#223")
            cv.create_oval(
                ex - 1.6 + exo,
                ey - 1.6 + eyo,
                ex + 1.6 + exo,
                ey + 1.6 + eyo,
                fill="#111",
                outline=""
            )

    def draw_ui(self):
        cv = self.cv

        cv.create_text(
            10, 8,
            anchor="nw",
            fill="#cfe6ff",
            font=("Consolas", 10, "bold"),
            text=f"Stage {self.stage}   Dust {self.collected}/{self.target}   Mass {self.mass:.2f}"
        )

        pulse_txt = f"Pulse {self.pulse_cd:.1f}s" if self.pulse_cd > 0 else "Pulse READY"
        status = f"Score {self.score}   High {self.high_score}   {pulse_txt}"
        cv.create_text(10, 26, anchor="nw", fill="#9fb3d8", font=("Consolas", 9), text=status)

        for i in range(max(0, self.lives)):
            x = 16 + i * 18
            y = 44
            cv.create_oval(x - 5, y - 5, x + 5, y + 5, fill="#ff5b6e", outline="#a32")

        fx = []
        if self.jerk_t > 0:
            fx.append(f"Jerk {self.jerk_t:.1f}")
        if self.slow_t > 0:
            fx.append(f"Slow {self.slow_t:.1f}")
        if self.shield_t > 0:
            fx.append(f"Shield {self.shield_t:.1f}")

        if fx:
            cv.create_text(10, 60, anchor="nw", fill="#ffe98a", font=("Consolas", 9), text=" ".join(fx))

        cv.create_text(
            self.W - 10, 8,
            anchor="ne",
            fill="#7d93b8",
            font=("Consolas", 9),
            text="Mouse steer · W/S mass · E pulse · P pause"
        )

        if self.msg_t > 0 and self.state == "playing":
            cv.create_text(
                self.W / 2,
                self.H - 24,
                fill="#ffe98a",
                font=("Consolas", 12, "bold"),
                text=self.msg
            )

    def draw_end(self):
        cv = self.cv
        cv.create_rectangle(0, 0, self.W, self.H, fill="#05060f", outline="")

        big = {
            "win": "VOID TIDY",
            "over": "BONKED",
            "error": "CRASH"
        }[self.state]

        sub = self.msg if self.state != "win" else "The void is tidy. The Comet Union is not."

        cv.create_text(self.W / 2, self.H / 2 - 50, fill="#ffffff", font=("Consolas", 38, "bold"), text=big)
        cv.create_text(self.W / 2, self.H / 2 + 5, fill="#ffd76a", font=("Consolas", 13), text=sub)
        cv.create_text(
            self.W / 2,
            self.H / 2 + 40,
            fill="#9fb3d8",
            font=("Consolas", 12),
            text=f"Score {self.score}   High Score {self.high_score}"
        )
        cv.create_text(self.W / 2, self.H / 2 + 75, fill="#9fb3d8", font=("Consolas", 10), text="Press Enter to restart")

    def tick(self):
        now = time.time()
        dt = min(0.033, max(0.001, now - self.last))
        self.last = now
        self.t += dt

        try:
            if self.state == "playing" and not self.paused:
                self.update(dt)

            self.msg_t = max(0.0, self.msg_t - dt)
            self.draw()
        except Exception as e:
            self.state = "error"
            self.msg = f"Crash: {e}"
            try:
                self.draw()
            except Exception:
                pass

        self.root.after(16, self.tick)


def main():
    try:
        Game2().root.mainloop()
    except tk.TclError as e:
        print(f"Could not open window: {e}")
        input("Press Enter to close.")
    except Exception as e:
        import traceback
        traceback.print_exc()
        input("Press Enter to close.")


if __name__ == "__main__":
    main()