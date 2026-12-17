import random

import arcade

# --- Constantes ---
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
WINDOW_TITLE = "Éclair animé"

NUM_SEGMENTS = 15  # Nombre de segments dans l'éclair
ZIGZAG_AMPLITUDE = 60  # Décalage horizontal max par point (zigzag)
FLICKER_INTERVAL = 3  # Frames entre chaque changement de forme
BACKGROUND_COLOR = (10, 10, 30)  # Bleu nuit


class Lightning:
    """Un éclair animé : zigzag aléatoire + branches + halo."""

    def __init__(self, x, y_top, y_bottom):
        self.x = x
        self.y_top = y_top
        self.y_bottom = y_bottom
        self.points = []
        self.branches = []
        self.frame_counter = 0
        self._generate()

    def _generate(self):
        """Génère une nouvelle forme d'éclair (zigzag + branches)."""
        # --- Éclair principal ---
        points = []
        step_y = (self.y_top - self.y_bottom) / NUM_SEGMENTS
        for i in range(NUM_SEGMENTS + 1):
            y = self.y_top - i * step_y
            if i == 0 or i == NUM_SEGMENTS:
                offset_x = 0  # Départ et arrivée alignés verticalement
            else:
                offset_x = random.randint(-ZIGZAG_AMPLITUDE, ZIGZAG_AMPLITUDE)
            points.append((self.x + offset_x, y))
        self.points = points

        # --- Branches aléatoires ---
        self.branches = []
        for _ in range(random.randint(2, 4)):
            start_idx = random.randint(2, NUM_SEGMENTS - 2)
            branch = [points[start_idx]]
            bx, by = points[start_idx]
            direction = random.choice([-1, 1])
            for _ in range(random.randint(2, 4)):
                bx += direction * random.randint(30, 60)
                by -= random.randint(20, 40)
                branch.append((bx, by))
                direction = random.choice([-1, 1])
            self.branches.append(branch)

    def update(self):
        """Change la forme de l'éclair régulièrement (effet de scintillement)."""
        self.frame_counter += 1
        if self.frame_counter >= FLICKER_INTERVAL:
            self.frame_counter = 0
            self._generate()

    def draw(self):
        """Dessine l'éclair : halo en plusieurs couches + cœur blanc."""
        # Halo (glow) : traits de plus en plus épais et transparents
        glow_layers = [
            (30, (255, 255, 180, 30)),
            (18, (255, 255, 120, 70)),
            (10, (255, 255, 80, 130)),
        ]
        for width, color in glow_layers:
            arcade.draw_line_strip(self.points, color, width)
            for branch in self.branches:
                arcade.draw_line_strip(branch, color, max(1, width // 2))

        # Cœur blanc éclatant
        arcade.draw_line_strip(self.points, arcade.color.WHITE, 4)
        for branch in self.branches:
            arcade.draw_line_strip(branch, arcade.color.WHITE, 2)


class GameView(arcade.View):
    def __init__(self):
        super().__init__()
        self.background_color = BACKGROUND_COLOR
        self.lightning = Lightning(
            x=WINDOW_WIDTH / 2,
            y_top=WINDOW_HEIGHT,
            y_bottom=0,
        )

    def on_update(self, delta_time):
        self.lightning.update()

    def on_draw(self):
        self.clear()
        self.lightning.draw()


def main():
    window = arcade.Window(WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE)
    game = GameView()
    window.show_view(game)
    arcade.run()


if __name__ == "__main__":
    main()
