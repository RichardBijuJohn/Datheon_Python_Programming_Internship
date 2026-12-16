import random
from pathlib import Path


MAX_INCORRECT_ATTEMPTS = 6
GAME_TITLE = "Hangman Word Game"
GAME_CATEGORY = "General_Vocabulary"
DIFFICULTY_LEVEL = "Standard"
POINTS_PER_CORRECT_GUESS = 10

HANGMAN_STAGES = [
    """
  +---+
  |   |
      |
      |
      |
      |
=========
""",
    """
  +---+
  |   |
  O   |
      |
      |
      |
=========
""",
    """
  +---+
  |   |
  O   |
  |   |
      |
      |
=========
""",
    """
  +---+
  |   |
  O   |
 /|   |
      |
      |
=========
""",
    """
  +---+
  |   |
  O   |
 /|\\  |
      |
      |
=========
""",
    """
  +---+
  |   |
  O   |
 /|\\  |
 /    |
      |
=========
""",
    """
  +---+
  |   |
  O   |
 /|\\  |
 / \\  |
      |
=========
""",
]


def load_words():
    """Read the word list from the words.txt file beside this script."""
    words_file = Path(__file__).parent / "words.txt"
    words = []

    try:
        with words_file.open("r", encoding="utf-8") as file:
            for line in file:
                word = line.strip()
                if word and not word.startswith("#"):
                    words.append(word.lower())
    except OSError as error:
        print(f"Could not read {words_file.name}: {error}")
        return []

    if not words:
        print(f"No words found in {words_file.name}. Add one word per line.")

    return words


def choose_word():
    """Choose a random word from the loaded word list."""
    words = load_words()
    if not words:
        return None
    return random.choice(words)


def select_difficulty():
    """Return the game's single configured difficulty level."""
    return DIFFICULTY_LEVEL


def select_category():
    """Return the game's single configured word category."""
    return GAME_CATEGORY


def display_word(secret_word, guessed_letters):
    """Display guessed letters and underscores for the remaining letters."""
    displayed_word = []
    for letter in secret_word:
        if letter in guessed_letters:
            displayed_word.append(letter)
        else:
            displayed_word.append("_")
    print(" ".join(displayed_word))


def display_hangman(incorrect_attempts):
    """Display the hangman stage for the current number of wrong guesses."""
    if incorrect_attempts < 0 or incorrect_attempts > MAX_INCORRECT_ATTEMPTS:
        raise ValueError("Incorrect attempts must be between 0 and 6.")
    print(HANGMAN_STAGES[incorrect_attempts])


def display_game_state(
    secret_word, guessed_letters, incorrect_attempts, score, hints_used, hint_limit,
    category, difficulty
):
    """Display the complete game state with consistent separators."""
    print("\n" + "=" * 42)
    print(GAME_TITLE.upper().center(42))
    print("=" * 42)
    print(f"Category: {category.replace('_', ' ')}")
    print(f"Difficulty level: {difficulty}")
    print("-" * 42)
    display_hangman(incorrect_attempts)
    print("Hidden word: ", end="")
    display_word(secret_word, guessed_letters)

    if guessed_letters:
        print("Guessed letters: " + ", ".join(sorted(guessed_letters)))
    else:
        print("Guessed letters: none")

    print(f"Remaining attempts: {MAX_INCORRECT_ATTEMPTS - incorrect_attempts}")
    print(f"Current score: {score}")
    remaining_hints = hint_limit - hints_used
    if remaining_hints:
        print(f"Hint availability: {remaining_hints} remaining (type 'hint')")
    else:
        print(f"Hint availability: Used ({hints_used}/{hint_limit})")
    print("-" * 42)


def display_end_screen(won, secret_word, incorrect_attempts, score):
    """Display a framed victory or defeat summary."""
    if won:
        title = "YOU WIN!"
        result_message = f"You guessed the word: {secret_word}"
    else:
        title = "GAME OVER"
        result_message = f"The secret word was: {secret_word}"

    print("\n" + "=" * 42)
    print(title.center(42))
    print("=" * 42)
    display_hangman(incorrect_attempts)
    print(result_message)
    print(f"Final score: {score}")
    print("=" * 42)


def get_guess(guessed_letters, hints_used=0, hint_limit=1):
    """Get a new alphabet letter or the player's one hint request."""
    while True:
        guess = input("Guess a letter, or type 'hint': ").strip().lower()

        if guess == "hint":
            if hints_used >= hint_limit:
                print("You have used all available hints for this word.")
                continue
            return guess

        if len(guess) != 1 or not guess.isalpha():
            print("Please enter a single alphabet letter.")
            continue

        if guess in guessed_letters:
            print("You have already guessed that letter.")
            continue

        return guess


def get_hint_limit(secret_word):
    """Choose one, two, or three hints based on the word length."""
    if len(secret_word) <= 5:
        return 1
    elif len(secret_word) <= 8:
        return 2
    else:
        return 3


def give_hint(secret_word, hint_number):
    """Return a clue for one letter position without returning the full word."""
    if len(secret_word) == 1:
        return "The word has only one letter."
    if hint_number == 1:
        return f"The word begins with '{secret_word[0]}'."
    position = hint_number - 1
    return f"Letter {position + 1} is '{secret_word[position]}'."


def calculate_score(current_score, correct_guess):
    """Add points for a correct letter and leave the score unchanged otherwise."""
    if correct_guess:
        return current_score + POINTS_PER_CORRECT_GUESS
    return current_score


def play_game():
    """Run one complete game of Hangman."""
    category = select_category()
    difficulty = select_difficulty()
    secret_word = choose_word()
    if not secret_word:
        return None

    guessed_letters = set()
    incorrect_attempts = 0
    hints_used = 0
    hint_limit = get_hint_limit(secret_word)
    score = 0

    while True:
        display_game_state(
            secret_word, guessed_letters, incorrect_attempts, score, hints_used,
            hint_limit, category, difficulty
        )
        guess = get_guess(guessed_letters, hints_used, hint_limit)
        if guess == "hint":
            hints_used += 1
            print(
                f"Hint {hints_used}/{hint_limit}: "
                f"{give_hint(secret_word, hints_used)}"
            )
            continue

        guessed_letters.add(guess)

        correct_guess = guess in secret_word
        score = calculate_score(score, correct_guess)
        if not correct_guess:
            incorrect_attempts += 1
            print(f"Incorrect guess: {guess}")
        else:
            print(f"Good guess: {guess}")

        if all(letter in guessed_letters for letter in secret_word):
            display_end_screen(True, secret_word, incorrect_attempts, score)
            return True

        if incorrect_attempts == MAX_INCORRECT_ATTEMPTS:
            display_end_screen(False, secret_word, incorrect_attempts, score)
            return False


def display_menu():
    """Show the main menu."""
    print("\n" + "=" * 34)
    print("       HANGMAN: WORD CHALLENGE")
    print("=" * 34)
    print("1. Start New Game")
    print("2. View Instructions")
    print("3. View Scoreboard")
    print("4. Exit Game")
    print("=" * 34)


def get_menu_choice():
    """Get a valid number from the main menu."""
    while True:
        choice = input("Choose an option (1-4): ").strip()
        if choice in {"1", "2", "3", "4"}:
            return choice
        print("Please enter a number from 1 to 4.")


def show_instructions():
    """Display the game instructions."""
    print("\nINSTRUCTIONS")
    print("Guess the hidden word one letter at a time.")
    print("Enter one alphabet letter per turn.")
    print("Repeated guesses do not use an attempt.")
    print("Type 'hint' for a clue: one hint for words up to 5 letters,")
    print("two for 6-8 letters, and three for words longer than 8 letters.")
    print("Incorrect guesses add a part to the hangman.")
    print("Guess every letter before your attempts run out to win.")


def update_scoreboard(scoreboard, won):
    """Record the result of a completed game."""
    if won:
        scoreboard["wins"] += 1
    else:
        scoreboard["losses"] += 1


def display_scoreboard(scoreboard):
    """Display wins and losses recorded during this session."""
    games_played = scoreboard["wins"] + scoreboard["losses"]
    print("\nSCOREBOARD (this session)")
    print(f"Wins: {scoreboard['wins']}")
    print(f"Losses: {scoreboard['losses']}")
    print(f"Games played: {games_played}")


def main():
    """Run the menu and respond to the player's selections."""
    scoreboard = {"wins": 0, "losses": 0}

    while True:
        display_menu()
        choice = get_menu_choice()

        if choice == "1":
            result = play_game()
            if result is not None:
                update_scoreboard(scoreboard, result)
        elif choice == "2":
            show_instructions()
        elif choice == "3":
            display_scoreboard(scoreboard)
        else:
            print("Thanks for playing Hangman. Goodbye!")
            break


if __name__ == "__main__":
    main()
