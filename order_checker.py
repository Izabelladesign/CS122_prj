"""Scoring and order-checking rules for Petal Perfect."""


STYLE_FLOWERS = {
    "romantic": {"Rose"},
    "cheerful": {"Sunflower", "Daisy", "Tulip"},
    "elegant": {"Lily", "Orchid"},
    "comforting": {"Lily", "Carnation", "Baby's Breath"},
}


def check_order(customer, bouquet, seconds_left=60):
    flowers = bouquet.flowers
    cost = bouquet.cost

    if len(flowers) < 2:
        return {
            "accepted": False,
            "score": 0,
            "stars": 0,
            "tip": 0,
            "title": "Needs Practice",
            "message": "Choose at least 2 flowers.",
        }

    score = 0

    # Required flower match: 40 points
    required_flowers = customer.required_flowers

    if not required_flowers and customer.requested_flower:
        required_flowers = [customer.requested_flower]

    has_required_flower = any(
        flower.name in required_flowers
        for flower in flowers
    )

    if has_required_flower:
        score += 40

    # Color match: 20 points
    preferred_colors = customer.preferred_colors

    matching_colors = sum(
        flower.color in preferred_colors
        for flower in flowers
    )

    if matching_colors > len(flowers) / 2:
        score += 20

    # Style match: 15 points
    style_flowers = STYLE_FLOWERS.get(customer.style, set())

    if (any(flower.name in style_flowers for flower in flowers)
            and (customer.style != "romantic" or len(flowers) >= 3)):
        score += 15

    # Budget: 15 points
    if cost <= customer.budget:
        score += 15
    elif cost <= customer.budget + 3:
        score += 5

    # Timing: 10 points
    if seconds_left >= 30:
        score += 10
    elif seconds_left >= 10:
        score += 6
    elif seconds_left > 0:
        score += 2

    # Rewards
    if score >= 90:
        stars = 3
        tip = 8
        title = "Perfect Petals"
    elif score >= 70:
        stars = 2
        tip = 4
        title = "Lovely Bouquet"
    elif score >= 50:
        stars = 1
        tip = 1
        title = "Nice Try"
    else:
        stars = 0
        tip = 0
        title = "Needs Practice"

    return {
        "accepted": True,
        "score": score,
        "stars": stars,
        "tip": tip,
        "title": title,
        "message": (
            f"{title}! Score: {score}/100 | "
            f"Stars: {stars} | Tip: ${tip}"
        ),
    }
