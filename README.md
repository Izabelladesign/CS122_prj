# Petal Perfect

A flower shop game made with Python and Arcade. Make bouquets for animal customers during a five-customer shift.

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python game.py
```

On Windows, activate the environment with `.venv\Scripts\activate` instead.

## Play

- Move with WASD or the arrow keys.
- Press Enter on the title screen to start, or on the final screen to start a new shift.
- Walk near a flower bucket and click it to add a stem. Bouquets hold up to six stems.
- Press U to remove the last flower or C to clear the bouquet.
- Press Escape to pause. In the pause menu, Escape resumes, R restarts the shift, and M returns to the main menu. Restarting or returning to the menu discards the current shift.
- Walk near the wrapping table and click it to submit your bouquet. The customer needs to have arrived first.
- Each shift has five randomly selected customers. Orders are scored based on flowers, colors, style, budget, and time. An expired order earns no points or tip.

Customer requests are in `data/customers.json`; flowers and prices are in `data/flowers.json`.
