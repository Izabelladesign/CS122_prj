import json
import random
from pathlib import Path

import arcade

from game_logic import (
    Bouquet,
    Customer,
    CustomerState,
    FLOWERS,
    can_interact,
)
from order_checker import check_order


SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
SCREEN_TITLE = "Petal Perfect"

CREAM = (250, 242, 220)
BLACK = (25, 25, 25)
DARK_BROWN = (75, 42, 25)
GREEN = (45, 120, 65)
HUD_BORDER = (104, 55, 35)
RED_TEXT = (160, 45, 45)

FRONT_DESK_RECT = (185, 445, 290, 95)
WRAPPING_RECT = (735, 35, 230, 205)

FLOWER_SPOTS = [
    (245, 300),
    (385, 300),
    (525, 300),
    (665, 300),
    (245, 165),
    (385, 165),
    (525, 165),
    (665, 165),
]

ORDER_PANEL_RECT = (620, 455, 350, 150)

CUSTOMERS_FILE = Path(__file__).parent / "data" / "customers.json"


with CUSTOMERS_FILE.open(encoding="utf-8") as file:
    CUSTOMER_DATA = json.load(file)


class PetalPerfectGame(arcade.Window):

    def __init__(self):
        super().__init__(
            SCREEN_WIDTH,
            SCREEN_HEIGHT,
            SCREEN_TITLE,
        )

        self.player_x = 500
        self.player_y = 230
        self.held_keys = set()

        self.bouquet = Bouquet()
        self.order_number = 0
        self.customer = None
        self.game_over = False

        self.time_left = 60.0
        self.total_score = 0
        self.total_stars = 0
        self.total_tips = 0

        self.status_message = (
            "Walk near a flower, then click it."
        )

        self.show_menu = True
        self.paused = False
        self.shift_customers = []

    def start_shift(self):
        self.show_menu = False
        self.paused = False
        self.game_over = False
        self.order_number = 0
        self.total_score = self.total_stars = self.total_tips = 0
        self.player_x, self.player_y = 500, 230
        self.held_keys.clear()
        self.shift_customers = random.sample(CUSTOMER_DATA, min(5, len(CUSTOMER_DATA)))
        self.spawn_customer()

    def spawn_customer(self):
        data = self.shift_customers[self.order_number]

        self.customer = Customer(
            name=data["name"],
            requested_flower=data["required_flowers"][0],
            budget=data["budget"],
            x=100,
            y=395,
            desk_target=(425, 395),
            door_target=(100, 395),
            occasion=data["occasion"],
            request=data["request"],
            required_flowers=data["required_flowers"],
            preferred_colors=data["preferred_colors"],
            style=data["style"],
        )

        self.bouquet.clear()
        self.time_left = 60.0

        self.status_message = (
            f"{data['name']} is entering the shop..."
        )

    def draw_background(self):
        r = arcade.draw_lbwh_rectangle_filled
        ink = (91, 52, 48)
        wood = (174, 105, 70)
        light_wood = (218, 157, 102)
        r(0, 0, 1000, 430, (201, 142, 108))
        r(0, 430, 1000, 270, (246, 205, 181))
        r(0, 426, 1000, 8, ink)
        for y in range(36, 425, 48):
            r(0, y, 1000, 3, (185, 122, 91))
            for x in range(120 if (y // 48) % 2 else 0, 1000, 240):
                r(x, y, 3, min(48, 426 - y), (185, 122, 91))
        r(35, 430, 110, 200, ink)
        r(45, 438, 90, 182, wood)
        r(53, 446, 74, 166, light_wood)
        r(108, 510, 8, 12, ink)
        r(225, 535, 160, 110, ink)
        r(233, 543, 144, 94, (153, 202, 197))
        r(302, 543, 8, 94, ink)
        r(233, 586, 144, 8, ink)
        r(185, 438, 290, 58, ink)
        r(193, 446, 274, 42, wood)
        r(185, 490, 290, 12, light_wood)
        for x in range(220, 460, 54):
            r(x, 450, 5, 36, ink)
        r(265, 502, 42, 18, ink)
        r(272, 508, 28, 12, (99, 111, 105))
        r(160, 55, 550, 32, ink)
        r(168, 63, 534, 20, wood)
        r(735, 35, 230, 145, ink)
        r(745, 45, 210, 125, wood)
        r(735, 165, 230, 20, light_wood)
        r(780, 110, 115, 42, (248, 224, 184))
        r(875, 125, 38, 12, (210, 130, 144))
        r(890, 100, 28, 25, (244, 208, 143))

    def draw_hud_card(self, label, value, left):
        colors = {"TIME": (249, 219, 194), "SCORE": (248, 227, 193),
                  "STARS": (245, 224, 160), "TIPS": (220, 231, 200)}
        arcade.draw_lbwh_rectangle_filled(left, 630, 82, 48, colors[label])
        arcade.draw_lbwh_rectangle_filled(left, 630, 82, 4, (193, 137, 116))
        for dx, dy in ((0, 3), (0, -3), (-3, 0), (3, 0)):
            arcade.draw_lbwh_rectangle_filled(left + 67 + dx, 664 + dy, 3, 3, (214, 139, 148))
        arcade.draw_lbwh_rectangle_filled(left + 67, 664, 3, 3, (248, 210, 133))

        arcade.draw_text(
            label,
            left + 8,
            655,
            DARK_BROWN,
            9,
        )

        arcade.draw_text(
            value,
            left + 8,
            637,
            BLACK,
            13,
        )

    def draw_flower_bucket(self, flower, x, y):
        r = arcade.draw_lbwh_rectangle_filled
        ink = (91, 52, 48)
        leaf = (96, 139, 100)
        palette = {"Rose": (192, 92, 102), "Tulip": (225, 151, 166),
                   "Sunflower": (234, 187, 91), "Lily": (248, 235, 204),
                   "Daisy": (248, 235, 204), "Orchid": (169, 132, 174),
                   "Carnation": (225, 151, 166), "Baby's Breath": (248, 235, 204)}
        bloom = palette[flower.name]
        r(x - 25, y - 35, 50, 32, ink)
        r(x - 19, y - 29, 38, 24, (178, 175, 150))
        r(x - 27, y - 7, 54, 8, (220, 211, 180))
        for dx, height in ((-18, 31), (0, 43), (18, 31)):
            r(x + dx - 3, y, 6, height, leaf)
            r(x + dx - 10, y + height - 6, 20, 12, bloom)
            r(x + dx - 6, y + height - 10, 12, 20, bloom)
            r(x + dx - 3, y + height - 3, 6, 6,
              (147, 91, 72) if flower.name == "Sunflower" else (245, 206, 139))

        label = f"{flower.name}  ${flower.price}"

        arcade.draw_text(
            label,
            x - 40,
            y - 55,
            BLACK,
            8,
        )

    @staticmethod
    def draw_animal(x, y, species, shirt, florist=False):
        """Draw a standing animal with ears, face, clothes, arms and feet."""
        pixel = 4
        coats = {"bunny": (241, 225, 205), "fox": (206, 130, 88),
                 "cat": (177, 160, 155), "bear": (166, 120, 93),
                 "duck": (244, 211, 133), "dog": (203, 172, 137),
                 "raccoon": (161, 160, 154)}
        species = species.lower()
        coat = coats.get(species, coats["dog"])
        colors = {"F": coat, "P": (225, 163, 166), "I": (74, 52, 51),
                  "M": (250, 232, 209), "N": (193, 119, 105), "T": shirt,
                  "A": (246, 225, 193), "L": (91, 72, 71),
                  "B": (67, 49, 49), "Y": (225, 160, 82)}
        ears = {
            "bunny": ("..FF....FF..", "..FPF..FPF..", "..FPF..FPF..", "..FFF..FFF.."),
            "cat": ("............", "..FF....FF..", "..FPF..FPF..", "..FFFFFFF..."),
            "fox": ("............", "..FF....FF..", "..FPF..FPF..", ".FFFFFFFFFF."),
            "bear": ("............", "..FF....FF..", ".FPFF..FFPF.", ".FFFFFFFFFF."),
            "dog": ("............", "............", ".FFF....FFF.", ".FFFFFFFFFF."),
            "duck": ("............", "....FFFF....", "...FFFFFF...", "..FFFFFFFF.."),
            "raccoon": ("............", "..FF....FF..", "..FPF..FPF..", ".FFFFFFFFFF."),
        }
        face = ("..FFFFFFFF..", "..FFIFFIFF..", "..FFMMMMFF..",
                "...FFNNFF...", "....FFFF....")
        if species == "duck":
            face = ("..FFFFFFFF..", "..FFIFFIFF..", "..FFFYYFFF..",
                    "...FFYYFF...", "....FFFF....")
        torso = ("...TTTTTT...", "..TTTTTTTT..", ".FFTTTTTTFF.",
                 ".FFTTTTTTFF.", "...TTTTTT...", "...LL..LL...", "..BBB..BBB..")
        if florist:
            torso = ("...TTTTTT...", "..TTAAAATT..", ".FFTAAAATFF.",
                     ".FFTAAAATFF.", "...TAAAAT...", "...LL..LL...", "..BBB..BBB..")
        rows = ears.get(species, ears["dog"]) + face + torso
        for row, line in enumerate(rows):
            for col, color in enumerate(line):
                if color in colors:
                    arcade.draw_lbwh_rectangle_filled(
                        x + (col - 6) * pixel, y + (8 - row) * pixel,
                        pixel, pixel, colors[color])

    def draw_end_screen(self):
        self.clear((246, 205, 181))
        r = arcade.draw_lbwh_rectangle_filled
        ink = (91, 52, 48)
        r(187, 64, 640, 572, (205, 150, 133))
        r(180, 72, 640, 572, ink)
        r(188, 80, 624, 556, (255, 239, 218))
        r(188, 590, 624, 46, (221, 157, 156))
        arcade.draw_text("SHIFT COMPLETE!", 500, 598, ink, 21,
                         anchor_x="center", bold=True)
        arcade.draw_text("Thanks for spending the day with us!", 500, 550,
                         DARK_BROWN, 16, anchor_x="center")

        self.draw_animal(500, 478, "bunny", (105, 151, 124), florist=True)
        for x, color in ((270, (225, 151, 166)), (730, (234, 187, 91))):
            r(x - 3, 456, 6, 50, (96, 139, 100))
            for dx, dy in ((-8, 0), (8, 0), (0, 8), (0, -8)):
                r(x + dx - 4, 510 + dy - 4, 8, 8, color)
            r(x - 4, 506, 8, 8, (248, 210, 133))

        cards = (("SCORE", f"{self.total_score} / 500", (249, 219, 194)),
                 ("STARS", f"{self.total_stars} / 15", (245, 224, 160)),
                 ("TIPS", f"${self.total_tips}", (220, 231, 200)))
        for i, (label, value, color) in enumerate(cards):
            left = 228 + i * 184
            r(left, 315, 176, 90, color)
            r(left, 315, 176, 5, (193, 137, 116))
            arcade.draw_text(label, left + 88, 378, DARK_BROWN, 11, anchor_x="center")
            arcade.draw_text(value, left + 88, 337, ink, 20, anchor_x="center")

        if self.total_score >= 400:
            title, message = "Petal Perfect Pro", "You're blooming marvelous!"
        elif self.total_score >= 250:
            title, message = "Blooming Talent", "Some-bunny is really blossoming!"
        else:
            title, message = "Neighborhood Florist", "Every flower starts as a seed. Keep growing!"

        arcade.draw_text(title, 500, 256, GREEN, 23, anchor_x="center")
        arcade.draw_text(message, 500, 215, DARK_BROWN, 15, anchor_x="center")
        r(297, 131, 406, 48, (221, 157, 156))
        arcade.draw_text("Press ENTER to open the shop again", 500, 147,
                         ink, 13, anchor_x="center")

    def on_draw(self):
        if self.show_menu:
            self.clear(CREAM)
            arcade.draw_text("PETAL PERFECT", 500, 520, GREEN, 38, anchor_x="center")
            arcade.draw_text("A cozy flower shop game", 500, 450, DARK_BROWN, 20, anchor_x="center")
            self.draw_animal(500, 345, "bunny", (105, 151, 124), florist=True)
            arcade.draw_text("Press ENTER to open the shop", 500, 230, DARK_BROWN, 19, anchor_x="center")
            arcade.draw_text("Move: WASD or arrows   |   Click nearby flowers and wrapping table",
                             500, 165, DARK_BROWN, 13, anchor_x="center")
            arcade.draw_text("U: undo   |   C: clear bouquet   |   ESC: pause", 500, 130, DARK_BROWN, 13, anchor_x="center")
            return
        if self.game_over:
            self.draw_end_screen()
            return

        self.clear(CREAM)
        self.draw_background()

        arcade.draw_text(
            "PETAL PERFECT",
            25,
            675,
            GREEN,
            15,
        )

        for flower, (x, y) in zip(
            FLOWERS,
            FLOWER_SPOTS,
        ):
            self.draw_flower_bucket(
                flower,
                x,
                y,
            )

        self.draw_animal(self.player_x, self.player_y, "bunny", (105, 151, 124), florist=True)

        if (
            self.customer
            and self.customer.state != CustomerState.GONE
        ):
            species = self.customer.name.split()[-1].lower()
            shirts = ((201, 136, 130), (135, 157, 177), (174, 142, 173),
                      (203, 166, 112), (121, 159, 144))
            self.draw_animal(self.customer.x, self.customer.y, species,
                             shirts[self.order_number % len(shirts)])

        order_left, order_bottom, order_width, order_height = (
            ORDER_PANEL_RECT
        )

        arcade.draw_lbwh_rectangle_filled(order_left + 4, order_bottom - 4, order_width, order_height, (205, 150, 133))
        arcade.draw_lbwh_rectangle_filled(order_left, order_bottom, order_width, order_height, (255, 239, 218))
        arcade.draw_lbwh_rectangle_filled(order_left, order_bottom + order_height - 8, order_width, 8, (221, 157, 156))

        arcade.draw_lbwh_rectangle_outline(
            order_left,
            order_bottom,
            order_width,
            order_height,
            HUD_BORDER,
            2,
        )

        if self.customer:
            required = (
                self.customer.required_flowers
                or [self.customer.requested_flower]
            )

            required_text = " or ".join(required)

            arcade.draw_text(
                (
                    f"{self.customer.name}   |   Budget: ${self.customer.budget}"
                ),
                order_left + 12,
                order_bottom + 121,
                DARK_BROWN,
                11,
            )
            arcade.draw_text(f"{self.customer.occasion}  |  Style: {self.customer.style}",
                             order_left + 12, order_bottom + 102, BLACK, 10)
            arcade.draw_text(f"Wants: {required_text}", order_left + 12,
                             order_bottom + 83, BLACK, 10)
            arcade.draw_text(f"Colors: {', '.join(self.customer.preferred_colors)}",
                             order_left + 12, order_bottom + 64, BLACK, 10)

        bouquet_names = ", ".join(
            flower.name
            for flower in self.bouquet.flowers
        )

        if not bouquet_names:
            bouquet_names = "empty"
        if len(bouquet_names) > 32:
            bouquet_names = bouquet_names[:29] + "..."

        arcade.draw_text(
            (
                f"Bouquet "
                f"({len(self.bouquet.flowers)}/6): "
                f"{bouquet_names}"
            ),
            order_left + 12,
            order_bottom + 45,
            BLACK,
            10,
        )

        arcade.draw_text(
            f"Cost: ${self.bouquet.cost}",
            order_left + 12,
            order_bottom + 26,
            BLACK,
            10,
        )

        arcade.draw_text(
            self.status_message,
            order_left + 12,
            order_bottom + 6,
            RED_TEXT,
            8,
            width=order_width - 24,
            multiline=True,
        )

        arcade.draw_lbwh_rectangle_filled(
            615,
            622,
            365,
            65,
            (255, 239, 218),
        )

        arcade.draw_lbwh_rectangle_outline(
            615,
            622,
            365,
            65,
            (180, 119, 108),
            3,
        )

        self.draw_hud_card(
            "TIME",
            f"{max(0, self.time_left):.0f}s",
            620,
        )

        self.draw_hud_card(
            "SCORE",
            str(self.total_score),
            710,
        )

        self.draw_hud_card(
            "STARS",
            str(self.total_stars),
            800,
        )

        self.draw_hud_card(
            "TIPS",
            f"${self.total_tips}",
            890,
        )

        arcade.draw_text(
            f"Customer {min(self.order_number + 1, 5)}/5",
            845,
            609,
            DARK_BROWN,
            8,
        )
        arcade.draw_text("ESC: pause", 18, 12, DARK_BROWN, 10)
        if self.paused:
            self.draw_pause_menu()

    def draw_pause_menu(self):
        arcade.draw_lbwh_rectangle_filled(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, (45, 31, 32, 150))
        arcade.draw_lbwh_rectangle_filled(307, 173, 400, 350, (91, 52, 48))
        arcade.draw_lbwh_rectangle_filled(300, 180, 400, 350, (255, 239, 218))
        arcade.draw_lbwh_rectangle_filled(300, 484, 400, 46, (221, 157, 156))
        arcade.draw_text("SHOP PAUSED", 500, 494, DARK_BROWN, 22, anchor_x="center")
        arcade.draw_text("Take a little breather!", 500, 440, DARK_BROWN, 16, anchor_x="center")
        arcade.draw_text("ESC   Resume shift", 500, 365, DARK_BROWN, 17, anchor_x="center")
        arcade.draw_text("R   Restart shift", 500, 315, DARK_BROWN, 17, anchor_x="center")
        arcade.draw_text("M   Return to main menu", 500, 265, DARK_BROWN, 17, anchor_x="center")
        arcade.draw_text("Restarting or leaving ends this shift.", 500, 210, RED_TEXT, 11, anchor_x="center")

    def on_key_press(self, key, modifiers):
        if self.show_menu or self.game_over:
            if key in (arcade.key.ENTER, arcade.key.RETURN):
                self.start_shift()
            return
        if key == arcade.key.ESCAPE:
            self.paused = not self.paused
            self.held_keys.clear()
            return
        if self.paused:
            if key == arcade.key.R:
                self.start_shift()
            elif key == arcade.key.M:
                self.paused = False
                self.show_menu = True
                self.held_keys.clear()
            return
        if key == arcade.key.U and self.bouquet.flowers:
            flower = self.bouquet.flowers.pop()
            self.status_message = f"Removed {flower.name}."
        elif key == arcade.key.C:
            self.bouquet.clear()
            self.status_message = "Bouquet cleared."
        self.held_keys.add(key)

    def on_key_release(self, key, modifiers):
        self.held_keys.discard(key)

    def on_mouse_press(
        self,
        x,
        y,
        button,
        modifiers,
    ):
        if self.show_menu or self.game_over or self.paused:
            return

        for flower, (flower_x, flower_y) in zip(
            FLOWERS,
            FLOWER_SPOTS,
        ):
            clicked_flower = (
                flower_x - 55 <= x <= flower_x + 55
                and flower_y - 60 <= y <= flower_y + 60
            )

            if clicked_flower:
                if can_interact(
                    self.player_x,
                    self.player_y,
                    flower_x,
                    flower_y,
                    maximum_distance=105,
                ):
                    if self.bouquet.add(flower):
                        self.status_message = (
                            f"Added {flower.name}."
                        )
                    else:
                        self.status_message = (
                            "Your bouquet is full."
                        )
                else:
                    self.status_message = (
                        "Walk closer to that flower first."
                    )

                return

        clicked_wrapping = (
            WRAPPING_RECT[0] <= x <= (
                WRAPPING_RECT[0] + WRAPPING_RECT[2]
            )
            and WRAPPING_RECT[1] <= y <= (
                WRAPPING_RECT[1] + WRAPPING_RECT[3]
            )
        )

        if clicked_wrapping:
            if not can_interact(
                self.player_x,
                self.player_y,
                WRAPPING_RECT[0] + 40,
                WRAPPING_RECT[1] + 60,
                maximum_distance=115,
            ):
                self.status_message = (
                    "Walk closer to the wrapping station first."
                )
                return

            if self.customer is None:
                return

            if self.customer.state != CustomerState.WAITING:
                self.status_message = (
                    "Wait for the customer to arrive."
                )
                return

            result = check_order(
                self.customer,
                self.bouquet,
                self.time_left,
            )

            self.status_message = result["message"]

            if result["accepted"]:
                self.total_score += result["score"]
                self.total_stars += result["stars"]
                self.total_tips += result["tip"]

                self.customer.complete_order()

    def player_hits_solid_furniture(self, x, y):
        # Collide with the base of each bucket, leaving room to reach its flowers.
        for flower_x, flower_y in FLOWER_SPOTS:
            if abs(x - flower_x) < 35 and flower_y - 45 < y < flower_y + 15:
                return True

        desk_left, desk_bottom, desk_width, desk_height = (
            FRONT_DESK_RECT
        )

        wrap_left, wrap_bottom, wrap_width, wrap_height = (
            WRAPPING_RECT
        )

        if (
            desk_left <= x <= desk_left + desk_width
            and desk_bottom <= y <= desk_bottom + desk_height
        ):
            return True

        if (
            wrap_left <= x <= wrap_left + wrap_width
            and wrap_bottom <= y <= wrap_bottom + wrap_height
        ):
            return True

        return False

    def on_update(self, delta_time):
        if self.show_menu or self.game_over or self.paused:
            return

        speed = 240 * delta_time
        move_x = 0
        move_y = 0

        if (
            arcade.key.A in self.held_keys
            or arcade.key.LEFT in self.held_keys
        ):
            move_x -= speed

        if (
            arcade.key.D in self.held_keys
            or arcade.key.RIGHT in self.held_keys
        ):
            move_x += speed

        if (
            arcade.key.W in self.held_keys
            or arcade.key.UP in self.held_keys
        ):
            move_y += speed

        if (
            arcade.key.S in self.held_keys
            or arcade.key.DOWN in self.held_keys
        ):
            move_y -= speed

        next_x = max(
            18,
            min(
                SCREEN_WIDTH - 18,
                self.player_x + move_x,
            ),
        )

        next_y = max(
            18,
            min(
                420,
                self.player_y + move_y,
            ),
        )

        # Move each axis separately so the player can slide around corners.
        if not self.player_hits_solid_furniture(next_x, self.player_y):
            self.player_x = next_x
        if not self.player_hits_solid_furniture(self.player_x, next_y):
            self.player_y = next_y

        if not self.customer:
            return

        if self.customer.state == CustomerState.WAITING:
            self.time_left -= delta_time

            if self.time_left <= 0:
                self.time_left = 0
                self.status_message = "Time's up! No points for this order."
                self.customer.complete_order()

        old_state = self.customer.state
        self.customer.update(delta_time)

        if (
            old_state == CustomerState.ENTERING
            and self.customer.state == CustomerState.WAITING
        ):
            self.status_message = (
                f"{self.customer.name} is waiting at the desk."
            )

        if self.customer.state == CustomerState.GONE:
            self.order_number += 1

            if self.order_number >= len(self.shift_customers):
                self.game_over = True
            else:
                self.spawn_customer()


if __name__ == "__main__":
    game = PetalPerfectGame()
    arcade.run()
