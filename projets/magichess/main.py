import arcade
import arcade.gui

SCREEN_TITLE = "Jeu en Plein Écran"


class HomeView(arcade.View):
    def __init__(self):
        super().__init__()
        self.background = arcade.load_texture("./assets/backgrounds/city.png")
        self.background2 = arcade.load_texture(".")

        # Boutons (UIAnchorLayout les centre automatiquement peu importe la taille de l'écran)
        self.manager = arcade.gui.UIManager()
        v_box = arcade.gui.UIBoxLayout(space_between=20)

        play_button = arcade.gui.UIFlatButton(text="Jouer", width=250)
        quit_button = arcade.gui.UIFlatButton(text="Quitter", width=250)
        v_box.add(play_button)
        v_box.add(quit_button)

        @play_button.event("on_click")
        def on_click_play(event):
            print("Lancement du jeu !")

        @quit_button.event("on_click")
        def on_click_quit(event):
            arcade.exit()

        anchor = arcade.gui.UIAnchorLayout()
        anchor.add(child=v_box, anchor_x="center_x", anchor_y="center_y")
        self.manager.add(anchor)

    def on_show_view(self):
        self.manager.enable()

    def on_hide_view(self):
        self.manager.disable()

    def on_draw(self):
        self.clear()

        zone_w = int(self.window.width / 2)
        zone_h = int(self.window.height)

        # 1. Garder les proportions sans étirer
        scale = max(zone_w / self.background.width, zone_h / self.background.height)
        new_w = self.background.width * scale
        new_h = self.background.height * scale

        # 2. Aligner à gauche (x = 0) pour occuper toute la moitié gauche
        # (ou x = (zone_w - new_w) / 2 si vous préférez centrer l'image dans cette moitié)
        x = 0
        y = (zone_h - new_h) / 2

        # 3. Couper net l'affichage à la moitié de l'écran (zone_w)
        self.window.ctx.scissor = (0, 0, zone_w, zone_h)
        arcade.draw_texture_rect(self.background, arcade.LBWH(x, y, new_w, new_h))
        self.window.ctx.scissor = (
            None  # Très important : réactiver tout l'écran pour la suite
        )

        # 4. Dessiner le reste normalement sur tout l'écran
        arcade.draw_text(
            "MON JEU",
            self.window.width / 2,
            self.window.height * 0.75,
            arcade.color.WHITE,
            font_size=50,
            anchor_x="center",
        )
        self.manager.draw()

    # Bonus : Permettre de basculer entre plein écran et fenêtré avec F11
    def on_key_press(self, key, modifiers):
        if key == arcade.key.F11:
            self.window.set_fullscreen(not self.window.fullscreen)
        elif key == arcade.key.ESCAPE:
            arcade.exit()


def main():
    # Ajouter fullscreen=True ici
    window = arcade.Window(title=SCREEN_TITLE, fullscreen=True)
    window.show_view(HomeView())
    arcade.run()


if __name__ == "__main__":
    main()
