import arcade

from game_logic import (
    Bouquet,
    Customer,
    CustomerState,
    FLOWERS,
    bouquet_is_acceptable,
    can_interact,
)

# Window
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
SCREEN_TITLE = "Petal Perfect"

# Basic colors (using RGB tuples avoids color-name compatibility problems)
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

# Locations
DOOR_X, DOOR_Y = 55, 545
DESK_X, DESK_Y = 360, 520
WRAP_X, WRAP_Y = 760, 95

FLOWER_SPOTS = [
    (130, 260),
    (290, 260),
    (450, 260),
    (610, 260),
    (770, 260),
]

FLOWER_COLORS = {
    "Rose": RED,
    "Tulip": PINK,
    "Sunflower": YELLOW,
    "Lily": WHITE,
    "Daisy": LIGHT_GRAY,
}

ORDERS = [
    ("Maya", "Sunflower", 28),
    ("Noah", "Rose", 30),
    ("Priya", "Daisy", 24),
]


class PetalPerfectGame(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)

        self.player_x = 180
        self.player_y = 105
        self.player_size = 32
        self.held_keys = set()

        self.bouquet = Bouquet()
        self.order_number = 0
        self.customer = None
        self.status_message = "Walk near a flower, then click it."

        self.spawn_customer()

    def spawn_customer(self):
        """Start the next customer at the door."""
        name, requested_flower, budget = ORDERS[self.order_number % len(ORDERS)]

        # Customer walks from the door to the open space behind the desk.
        self.customer = Customer(
            name=name,
            requested_flower=requested_flower,
            budget=budget,
            x=DOOR_X,
            y=DOOR_Y,
            desk_target=(510, 585),
            door_target=(DOOR_X, DOOR_Y),
        )

        self.bouquet.clear()
        self.status_message = f"{name} is entering the shop..."

    def draw_box(self, left, bottom, width, height, color, label, text_color=BLACK):
        """Arcade 3.3-compatible rectangle drawing helper."""
        arcade.draw_lbwh_rectangle_filled(left, bottom, width, height, color)

        arcade.draw_text(
            label,
            left + 8,
            bottom + height / 2 - 8,
            text_color,
            12,
        )

    def on_draw(self):
        # This explicitly clears and paints the window every frame.
        self.clear(CREAM)

        # Title
        arcade.draw_text(
            "PETAL PERFECT",
            25,
            660,
            GREEN,
            26,
        )

        # Door
        self.draw_box(25, 500, 100, 135, DARK_BROWN, "DOOR", WHITE)

        # Front desk: customer waits above/behind it.
        self.draw_box(350, 500, 310, 55, BROWN, "FRONT DESK", WHITE)

        # Wrapping station
        self.draw_box(740, 55, 205, 135, PURPLE, "WRAPPING", WHITE)

        # Flower displays
        for flower, (x, y) in zip(FLOWERS, FLOWER_SPOTS):
            flower_color = FLOWER_COLORS.get(flower.name, LIGHT_GRAY)

            self.draw_box(
                x - 55,
                y - 40,
                110,
                80,
                flower_color,
                f"{flower.name} ${flower.price}",
            )

        # Player square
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

        # Customer square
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

        # Bottom information panel
        arcade.draw_lbwh_rectangle_filled(15, 10, 700, 115, WHITE)

        if self.customer:
            arcade.draw_text(
                f"Customer: {self.customer.name} | Wants: {self.customer.requested_flower} | Budget: ${self.customer.budget}",
                25,
                100,
                BLACK,
                14,
            )

        bouquet_names = ", ".join(flower.name for flower in self.bouquet.flowers)
        if not bouquet_names:
            bouquet_names = "empty"

        arcade.draw_text(
            f"Bouquet ({len(self.bouquet.flowers)}/6): {bouquet_names}",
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

    def on_key_press(self, key, modifiers):
        self.held_keys.add(key)

    def on_key_release(self, key, modifiers):
        self.held_keys.discard(key)

    def on_mouse_press(self, x, y, button, modifiers):
        # Flower collection: click must be on a display AND player must be nearby.
        for flower, (flower_x, flower_y) in zip(FLOWERS, FLOWER_SPOTS):
            clicked_flower = (
                flower_x - 55 <= x <= flower_x + 55
                and flower_y - 40 <= y <= flower_y + 40
            )

            if clicked_flower:
                if can_interact(self.player_x, self.player_y, flower_x, flower_y):
                    if self.bouquet.add(flower):
                        self.status_message = f"Added {flower.name}."
                    else:
                        self.status_message = "Your bouquet is full."
                else:
                    self.status_message = "Walk closer to that flower first."
                return

        # Wrapping-station submission
        clicked_wrapping = 740 <= x <= 945 and 55 <= y <= 190

        if clicked_wrapping:
            if not can_interact(self.player_x, self.player_y, 740, 120):
                self.status_message = "Walk closer to the wrapping station first."
                return

            if self.customer is None:
                self.status_message = "Please wait for a customer."
                return

            accepted, message = bouquet_is_acceptable(self.customer, self.bouquet)
            self.status_message = message

            if accepted:
                self.customer.complete_order()

    def player_hits_solid_furniture(self, x, y):
        """Desk and wrapping station are solid obstacles."""

        # Front desk collision area
        if 330 <= x <= 680 and 480 <= y <= 575:
            return True

        # Wrapping station collision area
        if 720 <= x <= 965 and 35 <= y <= 210:
            return True

        return False

    def on_update(self, delta_time):
        speed = 240 * delta_time

        move_x = 0
        move_y = 0

        if arcade.key.A in self.held_keys or arcade.key.LEFT in self.held_keys:
            move_x -= speed
        if arcade.key.D in self.held_keys or arcade.key.RIGHT in self.held_keys:
            move_x += speed
        if arcade.key.W in self.held_keys or arcade.key.UP in self.held_keys:
            move_y += speed
        if arcade.key.S in self.held_keys or arcade.key.DOWN in self.held_keys:
            move_y -= speed

        next_x = max(18, min(SCREEN_WIDTH - 18, self.player_x + move_x))
        next_y = max(18, min(SCREEN_HEIGHT - 18, self.player_y + move_y))

        if not self.player_hits_solid_furniture(next_x, next_y):
            self.player_x = next_x
            self.player_y = next_y

        if self.customer:
            old_state = self.customer.state
            self.customer.update(delta_time)

            if (
                old_state == CustomerState.ENTERING
                and self.customer.state == CustomerState.WAITING
            ):
                self.status_message = (
                    f"{self.customer.name} is waiting behind the front desk."
                )

            # The next customer starts only after this one gets back to the door.
            if self.customer.state == CustomerState.GONE:
                self.order_number += 1
                self.spawn_customer()


if __name__ == "__main__":
    game = PetalPerfectGame()
    arcade.run()