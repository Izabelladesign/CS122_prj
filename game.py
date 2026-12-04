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
BLACK = (25, 25, 25)
WHITE = (255, 255, 255)
BLUE = (55, 130, 235)
ORANGE = (245, 150, 55)
BROWN = (125, 75, 40)
DARK_BROWN = (75, 42, 25)
PURPLE = (145, 90, 190)
GREEN = (45, 120, 65)
RED = (210, 75, 75)
PINK = (245, 145, 180)
YELLOW = (245, 205, 55)
LIGHT_GRAY = (220, 220, 220)


DOOR_X, DOOR_Y = 55, 545


FLOWER_SPOTS = [
    (130, 260),
    (290, 260),
    (450, 260),
    (610, 260),
    (770, 260),
    (130, 380),
    (290, 380),
    (450, 380),
]


FLOWER_COLORS = {
    "Rose": RED,
    "Tulip": PINK,
    "Sunflower": YELLOW,
    "Lily": WHITE,
    "Daisy": LIGHT_GRAY,
    "Orchid": PURPLE,
    "Carnation": PINK,
    "Baby's Breath": WHITE,
}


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

        self.player_x = 180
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

        self.spawn_customer()

    def spawn_customer(self):
        data = CUSTOMER_DATA[
            self.order_number % len(CUSTOMER_DATA)
        ]

        self.customer = Customer(
            name=data["name"],
            requested_flower=data["required_flowers"][0],
            budget=data["budget"],
            x=DOOR_X,
            y=DOOR_Y,
            desk_target=(510, 585),
            door_target=(DOOR_X, DOOR_Y),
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

    def draw_box(
        self,
        left,
        bottom,
        width,
        height,
        color,
        label,
        text_color=BLACK,
    ):
        arcade.draw_lbwh_rectangle_filled(
            left,
            bottom,
            width,
            height,
            color,
        )

        arcade.draw_text(
            label,
            left + 8,
            bottom + height / 2 - 8,
            text_color,
            12,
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

        arcade.draw_text(
            "PETAL PERFECT",
            25,
            660,
            GREEN,
            26,
        )

        self.draw_box(
            25,
            500,
            100,
            135,
            DARK_BROWN,
            "DOOR",
            WHITE,
        )

        self.draw_box(
            350,
            500,
            310,
            55,
            BROWN,
            "FRONT DESK",
            WHITE,
        )

        self.draw_box(
            740,
            55,
            205,
            135,
            PURPLE,
            "WRAPPING",
            WHITE,
        )

        for flower, (x, y) in zip(FLOWERS, FLOWER_SPOTS):
            flower_color = FLOWER_COLORS.get(
                flower.name,
                LIGHT_GRAY,
            )

            self.draw_box(
                x - 55,
                y - 40,
                110,
                80,
                flower_color,
                f"{flower.name} ${flower.price}",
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

        if self.customer and self.customer.state != CustomerState.GONE:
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

        arcade.draw_lbwh_rectangle_filled(
            15,
            10,
            700,
            115,
            WHITE,
        )

        if self.customer:
            required_flowers = self.customer.required_flowers

            if not required_flowers:
                required_flowers = [
                    self.customer.requested_flower
                ]

            required_text = " or ".join(required_flowers)

            arcade.draw_text(
                (
                    f"Customer: {self.customer.name} | "
                    f"Wants: {required_text} | "
                    f"Budget: ${self.customer.budget}"
                ),
                25,
                100,
                BLACK,
                14,
            )

        bouquet_names = ", ".join(
            flower.name for flower in self.bouquet.flowers
        )

        if not bouquet_names:
            bouquet_names = "empty"

        arcade.draw_text(
            (
                f"Bouquet ({len(self.bouquet.flowers)}/6): "
                f"{bouquet_names}"
            ),
            25,
            72,
            BLACK,
            13,
        )

        arcade.draw_text(
            f"Cost: ${self.bouquet.cost}",
            25,
            48,
            BLACK,
            13,
        )

        arcade.draw_text(
            self.status_message,
            25,
            24,
            (160, 45, 45),
            13,
        )

        arcade.draw_text(
            "WASD / arrows: move",
            735,
            660,
            BLACK,
            12,
        )

        arcade.draw_text(
            "Click nearby flowers to collect",
            735,
            638,
            BLACK,
            12,
        )

        arcade.draw_text(
            "Click WRAPPING nearby to submit",
            735,
            616,
            BLACK,
            12,
        )

        arcade.draw_text(
            f"Time: {max(0, self.time_left):.0f}s",
            735,
            570,
            BLACK,
            12,
        )

        arcade.draw_text(
            f"Score: {self.total_score}",
            735,
            546,
            BLACK,
            12,
        )

        arcade.draw_text(
            f"Stars: {self.total_stars} | Tips: ${self.total_tips}",
            735,
            522,
            BLACK,
            12,
        )

        arcade.draw_text(
            f"Customer {self.order_number + 1}/5",
            735,
            498,
            BLACK,
            12,
        )

    def on_key_press(self, key, modifiers):
        if not self.game_over:
            self.held_keys.add(key)

    def on_key_release(self, key, modifiers):
        self.held_keys.discard(key)

    def on_mouse_press(self, x, y, button, modifiers):
        if self.game_over:
            return

        for flower, (flower_x, flower_y) in zip(
            FLOWERS,
            FLOWER_SPOTS,
        ):
            clicked_flower = (
                flower_x - 55 <= x <= flower_x + 55
                and flower_y - 40 <= y <= flower_y + 40
            )

            if clicked_flower:
                if can_interact(
                    self.player_x,
                    self.player_y,
                    flower_x,
                    flower_y,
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
            740 <= x <= 945
            and 55 <= y <= 190
        )

        if clicked_wrapping:
            if not can_interact(
                self.player_x,
                self.player_y,
                740,
                120,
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
        if 330 <= x <= 680 and 480 <= y <= 575:
            return True

        if 720 <= x <= 965 and 35 <= y <= 210:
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
            min(SCREEN_WIDTH - 18, self.player_x + move_x),
        )

        next_y = max(
            18,
            min(SCREEN_HEIGHT - 18, self.player_y + move_y),
        )

        if not self.player_hits_solid_furniture(next_x, next_y):
            self.player_x = next_x
            self.player_y = next_y

        if self.customer:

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