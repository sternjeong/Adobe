"""Fixed retouching recipes.

Each recipe is a plain dict of parameters consumed by processor.apply_recipe.

"dark_academia" was derived from a set of reference photos the user liked
(no original "before" shots were available, so this is a hand-tuned
stylization rather than a diff of a real before/after pair): lifted/matte
blacks, warm orange-brown cast, reduced saturation, edge vignette, and a
touch of grain. Expect to retune these numbers once real before/after
example pairs are provided.

Tone curve control points are (input, output) pairs in the 0-255 range,
interpolated into a 256-entry lookup table by processor.py.
"""

RECIPES = {
    "dark_academia": {
        "id": "dark_academia",
        "name": "Dark Academia",
        "exposure_ev": -0.25,
        "white_balance": {"r": 1.12, "g": 1.0, "b": 0.78},
        "contrast": 0.92,
        "tone_curve": {
            "r": [(0, 18), (64, 70), (128, 130), (192, 205), (255, 240)],
            "g": [(0, 14), (64, 62), (128, 122), (192, 190), (255, 230)],
            "b": [(0, 20), (64, 55), (128, 100), (192, 160), (255, 210)],
        },
        "saturation": 0.85,
        "vignette": {"enabled": True, "strength": 0.35},
        "grain": {"enabled": True, "amount": 0.02},
    },
}


def list_cases():
    return [{"id": r["id"], "name": r["name"]} for r in RECIPES.values()]


def get_recipe(case_id: str):
    return RECIPES.get(case_id)
