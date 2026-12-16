import arcade
import arcade.gui

SCREEN_TITLE = "Jeu en Plein Écran"


class HomeView(arcade.View):
    def __init__(self):
        super().__init__()
        self.background = arcade.load_texture("./assets/backgrounds/city.png")
        self.background2 = arcade.load_texture("./assets/backgrounds/house.png")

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

    def _draw_side_texture(self, texture, zone_x, zone_w, zone_h):
        """Dessine une texture 'cover' dans une zone rectangulaire, en coupant net
        tout ce qui dépasse (grâce au scissor)."""
        scale = max(zone_w / texture.width, zone_h / texture.height)
        new_w = texture.width * scale
        new_h = texture.height * scale

        # Centrer horizontalement dans la zone
        x = zone_x + (zone_w - new_w) / 2
        y = (zone_h - new_h) / 2

        # Scissor = uniquement la zone demandée
        self.window.ctx.scissor = (zone_x, 0, zone_w, zone_h)
        arcade.draw_texture_rect(texture, arcade.LBWH(x, y, new_w, new_h))
        self.window.ctx.scissor = None  # Réactiver tout l'écran

    def on_draw(self):
        self.clear()

        # Dimensions de l'écran
        w = int(self.window.width)
        h = int(self.window.height)

        # Moitié gauche = city, moitié droite = house
        half_w = w // 2

        self._draw_side_texture(self.background, zone_x=0, zone_w=half_w, zone_h=h)
        self._draw_side_texture(
            self.background2, zone_x=half_w, zone_w=w - half_w, zone_h=h
        )

        # Titre par-dessus
        arcade.draw_text(
            "MON JEU",
            w / 2,
            h * 0.75,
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
    window = arcade.Window(title=SCREEN_TITLE, fullscreen=True)
    window.show_view(HomeView())
    arcade.run()


if __name__ == "__main__":
    main()
