import json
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
WALL = (248, 205, 173)
FLOOR = (169, 93, 49)
FLOOR_LINE = (119, 62, 38)
BLACK = (25, 25, 25)
WHITE = (255, 255, 255)
BLUE = (55, 130, 235)
ORANGE = (245, 150, 55)
BROWN = (125, 75, 40)
DARK_BROWN = (75, 42, 25)
GREEN = (45, 120, 65)
PURPLE = (145, 90, 190)
HUD_CREAM = (255, 235, 198)
HUD_BORDER = (104, 55, 35)
RED_TEXT = (160, 45, 45)

DOOR_RECT = (25, 475, 125, 175)
WINDOW_RECT = (205, 520, 190, 125)
FRONT_DESK_RECT = (185, 445, 290, 95)
SHELF_RECT = (170, 155, 590, 285)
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

ORDER_PANEL_RECT = (620, 500, 350, 95)

FLOWER_IMAGE_FILES = {
    "Rose": "rose_bucket.png",
    "Tulip": "tulip_bucket.png",
    "Sunflower": "sunflower_bucket.png",
    "Lily": "lily_bucket.png",
    "Daisy": "daisy_bucket.png",
    "Orchid": "orchid_bucket.png",
    "Carnation": "carnation_bucket.png",
    "Baby's Breath": "babys_breath_bucket.png",
}

CUSTOMERS_FILE = Path(__file__).parent / "data" / "customers.json"
ASSETS_FOLDER = Path(__file__).parent / "assets" / "PNGS"

BACKGROUND_IMAGE = ASSETS_FOLDER / "shop_background.png"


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
        self.player_y = 105
        self.player_size = 32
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

        self.bucket_textures = {}

        for flower in FLOWERS:
            image_name = FLOWER_IMAGE_FILES.get(flower.name)

            if image_name:
                image_path = ASSETS_FOLDER / image_name

                if image_path.exists():
                    self.bucket_textures[flower.name] = (
                        arcade.load_texture(image_path)
                    )

        self.background_texture = self.load_texture(
            BACKGROUND_IMAGE
        )

        self.spawn_customer()

    @staticmethod
    def load_texture(path):
        if path.exists():
            return arcade.load_texture(path)

        return None

    def spawn_customer(self):
        data = CUSTOMER_DATA[
            self.order_number % len(CUSTOMER_DATA)
        ]

        self.customer = Customer(
            name=data["name"],
            requested_flower=data["required_flowers"][0],
            budget=data["budget"],
            x=25,
            y=DOOR_RECT[1] + 80,
            desk_target=(520, 585),
            door_target=(25, DOOR_RECT[1] + 80),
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
        if self.background_texture:
            arcade.draw_texture_rect(
                self.background_texture,
                arcade.LBWH(
                    0,
                    0,
                    SCREEN_WIDTH,
                    SCREEN_HEIGHT,
                ),
                pixelated=True,
            )

            # Cover the unnecessary wall shelf.
            arcade.draw_lbwh_rectangle_filled(
                445,
                510,
                340,
                180,
                WALL,
            )

            return

        arcade.draw_lbwh_rectangle_filled(
            0,
            190,
            SCREEN_WIDTH,
            SCREEN_HEIGHT - 190,
            WALL,
        )

        arcade.draw_lbwh_rectangle_filled(
            0,
            0,
            SCREEN_WIDTH,
            190,
            FLOOR,
        )

        for y in range(20, 190, 32):
            arcade.draw_line(
                0,
                y,
                SCREEN_WIDTH,
                y,
                FLOOR_LINE,
                2,
            )

        arcade.draw_line(
            0,
            190,
            SCREEN_WIDTH,
            190,
            DARK_BROWN,
            5,
        )

    def draw_hud_card(self, label, value, left):
        arcade.draw_lbwh_rectangle_filled(
            left,
            630,
            82,
            48,
            HUD_CREAM,
        )

        arcade.draw_lbwh_rectangle_outline(
            left,
            630,
            82,
            48,
            HUD_BORDER,
            2,
        )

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
        texture = self.bucket_textures.get(
            flower.name
        )

        if texture:
            arcade.draw_texture_rect(
                texture,
                arcade.LBWH(
                    x - 50,
                    y - 38,
                    100,
                    105,
                ),
                pixelated=True,
            )

        label = f"{flower.name}  ${flower.price}"

        arcade.draw_text(
            label,
            x - 48,
            y - 55,
            BLACK,
            8,
        )

    def draw_end_screen(self):
        self.clear(CREAM)

        arcade.draw_text(
            "SHIFT COMPLETE!",
            300,
            570,
            GREEN,
            34,
        )

        arcade.draw_text(
            "Thank you for running Petal Perfect!",
            285,
            510,
            BLACK,
            18,
        )

        arcade.draw_text(
            f"Final Score: {self.total_score}",
            350,
            420,
            BLACK,
            22,
        )

        arcade.draw_text(
            f"Stars Earned: {self.total_stars}",
            350,
            370,
            BLACK,
            20,
        )

        arcade.draw_text(
            f"Tips Earned: ${self.total_tips}",
            350,
            320,
            BLACK,
            20,
        )

        if self.total_score >= 400:
            title = "Petal Perfect Pro"
        elif self.total_score >= 250:
            title = "Blooming Talent"
        else:
            title = "Neighborhood Florist"

        arcade.draw_text(
            title,
            370,
            240,
            PURPLE,
            26,
        )

        arcade.draw_text(
            "You completed all five customer orders!",
            300,
            160,
            BLACK,
            16,
        )

    def on_draw(self):
        if self.game_over:
            self.draw_end_screen()
            return

        self.clear(CREAM)
        self.draw_background()

        arcade.draw_text(
            "PETAL PERFECT",
            25,
            660,
            GREEN,
            26,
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

        arcade.draw_lbwh_rectangle_filled(
            self.player_x - self.player_size / 2,
            self.player_y - self.player_size / 2,
            self.player_size,
            self.player_size,
            BLUE,
        )

        arcade.draw_text(
            "PLAYER",
            self.player_x - 26,
            self.player_y - 32,
            BLACK,
            11,
        )

        if (
            self.customer
            and self.customer.state != CustomerState.GONE
        ):
            arcade.draw_lbwh_rectangle_filled(
                self.customer.x - 16,
                self.customer.y - 16,
                32,
                32,
                ORANGE,
            )

            arcade.draw_text(
                "CUSTOMER",
                self.customer.x - 35,
                self.customer.y - 31,
                BLACK,
                10,
            )

        order_left, order_bottom, order_width, order_height = (
            ORDER_PANEL_RECT
        )

        arcade.draw_lbwh_rectangle_filled(
            order_left,
            order_bottom,
            order_width,
            order_height,
            HUD_CREAM,
        )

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
                    f"Customer: {self.customer.name} | "
                    f"Wants: {required_text} | "
                    f"Budget: ${self.customer.budget}"
                ),
                order_left + 12,
                order_bottom + 70,
                BLACK,
                10,
            )

        bouquet_names = ", ".join(
            flower.name
            for flower in self.bouquet.flowers
        )

        if not bouquet_names:
            bouquet_names = "empty"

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
            order_bottom + 22,
            BLACK,
            10,
        )

        arcade.draw_text(
            self.status_message,
            order_left + 175,
            order_bottom + 22,
            RED_TEXT,
            9,
        )

        # Small horizontal HUD.
        arcade.draw_lbwh_rectangle_filled(
            615,
            622,
            365,
            65,
            HUD_CREAM,
        )

        arcade.draw_lbwh_rectangle_outline(
            615,
            622,
            365,
            65,
            HUD_BORDER,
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
            605,
            DARK_BROWN,
            10,
        )

    def on_key_press(self, key, modifiers):
        if not self.game_over:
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
        if self.game_over:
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
        if self.game_over:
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
                SCREEN_HEIGHT - 18,
                self.player_y + move_y,
            ),
        )

        if not self.player_hits_solid_furniture(
            next_x,
            next_y,
        ):
            self.player_x = next_x
            self.player_y = next_y

        if not self.customer:
            return

        if self.customer.state == CustomerState.WAITING:
            self.time_left -= delta_time

            if self.time_left <= 0:
                result = check_order(
                    self.customer,
                    self.bouquet,
                    0,
                )

                self.status_message = (
                    "Time's up! " + result["message"]
                )

                self.total_score += result["score"]
                self.total_stars += result["stars"]
                self.total_tips += result["tip"]

                self.customer.complete_order()

        old_state = self.customer.state
        self.customer.update(delta_time)

        if (
            old_state == CustomerState.ENTERING
            and self.customer.state == CustomerState.WAITING
        ):
            self.status_message = (
                f"{self.customer.name} is waiting "
                "behind the front desk."
            )

        if self.customer.state == CustomerState.GONE:
            self.order_number += 1

            if self.order_number >= 5:
                self.game_over = True
            else:
                self.spawn_customer()


if __name__ == "__main__":
    game = PetalPerfectGame()
    arcade.run()