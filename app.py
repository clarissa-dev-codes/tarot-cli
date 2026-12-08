import random
import database as db
import os

SPREADS = {
    "1": ("Single Card Draw", ["Core Focus"]),
    "2": ("Three-Card Spread", ["The Past", "The Present", "The Future"]),
    "3": ("Situation / Action / Outcome", ["The Situation", "Recommended Action", "Likely Outcome"])
}


def handle_import_txt():
    deck = select_deck()
    if not deck:
        return

    filepath = input("Enter path to .txt file (e.g., sample_deck.txt): ").strip()
    if not os.path.isfile(filepath):
        print(f"File not found: '{filepath}'")
        return

    cards_to_insert = []
    errors = []

    with open(filepath, "r", encoding="utf-8") as f:
        for line_num, raw_line in enumerate(f, start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue

            parts = line.split("|")
            if len(parts) != 5:
                errors.append(f"Line {line_num}: expected 5 fields separated by '|', got {len(parts)}")
                continue

            cards_to_insert.append(tuple(parts))

    if errors:
        print("\nFormatting issues found (these lines were skipped):")
        for err in errors:
            print(f"  - {err}")

    if not cards_to_insert:
        print("No valid cards found to import.")
        return

    count = db.bulk_add_cards(deck["id"], cards_to_insert)
    print(f"Successfully imported {count} cards into '{deck['name']}'.")


def select_deck():
    decks = db.get_decks()
    if not decks:
        print("\nNo decks found. Please create a deck first.")
        return None

    print("\n--- Available Decks ---")
    for d in decks:
        print(f"[{d['id']}] {d['name']} - {d['description']}")

    choice = input("\nEnter Deck ID: ").strip()
    if not choice.isdigit():
        print("Invalid ID.")
        return None

    deck_id = int(choice)
    for d in decks:
        if d["id"] == deck_id:
            return d
    print("Deck not found.")
    return None

def handle_add_deck():
    print("\n--- Create New Deck ---")
    name = input("Deck Name (e.g., Rider-Waite, Thoth, Custom): ").strip()
    if not name:
        print("Deck name cannot be empty.")
        return
    desc = input("Short Description (optional): ").strip()

    deck_id = db.add_deck(name, desc)
    if deck_id:
        print(f"Created deck '{name}' (ID: {deck_id}).")
    else:
        print(f"A deck named '{name}' already exists.")

def handle_add_cards():
    deck = select_deck()
    if not deck:
        return

    print(f"\nAdding cards to '{deck['name']}'. Leave Card Name blank to stop.")
    while True:
        print("\n--- New Card ---")
        name = input("Card Name (e.g., The Fool): ").strip()
        if not name:
            break

        up_kw = input("Upright Keywords (comma-separated, e.g., beginnings, leap of faith): ")
        up_mean = input("Upright Full Meaning: ")
        rev_kw = input("Reversed Keywords (comma-separated, e.g., recklessness, hesitation): ")
        rev_mean = input("Reversed Full Meaning: ")

        db.add_card(deck["id"], name, up_kw, up_mean, rev_kw, rev_mean)
        print(f"Saved '{name}' to {deck['name']}.")

def handle_delete_deck():
    deck = select_deck()
    if not deck:
        return

    cards = db.get_cards_by_deck(deck["id"])
    confirm = input(
        f"Are you sure you want to delete '{deck['name']}' and all {len(cards)} of its cards? (y/n): "
    ).strip().lower()

    if confirm == "y":
        if db.delete_deck(deck["id"]):
            print(f"Deleted deck '{deck['name']}'.")
        else:
            print("Failed to delete deck.")
    else:
        print("Deletion canceled.")


def handle_browse_deck():
    deck = select_deck()
    if not deck:
        return

    cards = db.get_cards_by_deck(deck["id"])
    print(f"\n--- {deck['name']} ({len(cards)} cards) ---")
    if not cards:
        print("This deck has no cards yet.")
        return

    for c in cards:
        print(f"\n* {c['name']}")
        print(f"  Upright [{c['upright_keywords']}]: {c['upright_meaning']}")
        print(f"  Reversed [{c['reversed_keywords']}]: {c['reversed_meaning']}")

def synthesize_reading(drawn_cards, question):
    print("\n========================================")
    print("           POSSIBLE READING             ")
    print("========================================")
    if question:
        print(f"Question: {question}\n")

    narrative_parts = []
    for position, card, is_reversed in drawn_cards:
        orientation = "Reversed" if is_reversed else "Upright"
        keywords = card["reversed_keywords"] if is_reversed else card["upright_keywords"]
        meaning = card["reversed_meaning"] if is_reversed else card["upright_meaning"]

        print(f"[{position}] -> {card['name']} ({orientation})")
        print(f"Keywords: {keywords}")
        print(f"Meaning:  {meaning}\n")

        first_keyword = keywords.split(",")[0].strip().lower() if keywords else "change"
        if is_reversed:
            narrative_parts.append(
                f"Regarding {position.lower()}, {card['name']} (Reversed) points toward "
                f"internal blocks or challenges around {first_keyword}."
            )
        else:
            narrative_parts.append(
                f"For {position.lower()}, {card['name']} (Upright) highlights "
                f"clear energy surrounding {first_keyword}."
            )

    print("--- Summary Interpretation ---")
    print(" ".join(narrative_parts))
    print("========================================\n")

def handle_reading():
    deck = select_deck()
    if not deck:
        return

    cards = db.get_cards_by_deck(deck["id"])
    if not cards:
        print("This deck has no cards yet. Add some cards before doing a reading.")
        return

    print("\n--- Choose a Spread ---")
    for key, (title, positions) in SPREADS.items():
        print(f"[{key}] {title} ({len(positions)} cards)")

    spread_choice = input("Select Spread: ").strip()
    if spread_choice not in SPREADS:
        print("Invalid spread choice.")
        return

    spread_title, positions = SPREADS[spread_choice]
    if len(cards) < len(positions):
        print(f"Not enough cards in '{deck['name']}'. Need at least {len(positions)}, found {len(cards)}.")
        return

    question = input("Enter your question or focus (optional): ").strip()

    sampled_cards = random.sample(cards, len(positions))
    drawn_cards = []
    for pos, card in zip(positions, sampled_cards):
        is_reversed = random.choice([True, False])
        drawn_cards.append((pos, card, is_reversed))

    synthesize_reading(drawn_cards, question)
def main():
    db.init_db()
    while True:
        print("\n=== TAROT CLI ===")
        print("1. Perform a Reading")
        print("2. Create a New Deck")
        print("3. Add Cards Manually to a Deck")
        print("4. Import Cards from a .txt File")
        print("5. Browse Cards in a Deck")
        print("6. Delete a Deck")
        print("7. Exit")

        choice = input("Choose an option (1-7): ").strip()
        if choice == "1":
            handle_reading()
        elif choice == "2":
            handle_add_deck()
        elif choice == "3":
            handle_add_cards()
        elif choice == "4":
            handle_import_txt()
        elif choice == "5":
            handle_browse_deck()
        elif choice == "6":
            handle_delete_deck()
        elif choice == "7":
            print("Goodbye.")
            break
        else:
            print("Invalid option. Please enter 1-7.")


if __name__ == "__main__":
    main()
