import random
from pathlib import Path


MAX_INCORRECT_ATTEMPTS = 6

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


def get_guess(guessed_letters):
    """Get one new alphabet letter from the player."""
    while True:
        guess = input("Guess a letter: ").lower()

        if len(guess) != 1 or not guess.isalpha():
            print("Please enter a single alphabet letter.")
            continue

        if guess in guessed_letters:
            print("You have already guessed that letter.")
            continue

        return guess


def play_game():
    """Run one complete game of Hangman."""
    secret_word = choose_word()
    if not secret_word:
        return

    guessed_letters = set()
    incorrect_attempts = 0

    print("\n=== HANGMAN ===")
    while True:
        display_hangman(incorrect_attempts)
        display_word(secret_word, guessed_letters)

        if guessed_letters:
            print("Guessed letters: " + ", ".join(sorted(guessed_letters)))
        else:
            print("Guessed letters: none")

        print(f"Remaining attempts: {MAX_INCORRECT_ATTEMPTS - incorrect_attempts}")
        guess = get_guess(guessed_letters)
        guessed_letters.add(guess)

        if guess not in secret_word:
            incorrect_attempts += 1
            print(f"Incorrect guess: {guess}")
        else:
            print(f"Good guess: {guess}")

        print(f"Remaining attempts: {MAX_INCORRECT_ATTEMPTS - incorrect_attempts}")

        if all(letter in guessed_letters for letter in secret_word):
            display_word(secret_word, guessed_letters)
            print("Congratulations! You guessed the word.")
            break

        if incorrect_attempts == MAX_INCORRECT_ATTEMPTS:
            display_hangman(incorrect_attempts)
            print(f"You ran out of attempts. The word was: {secret_word}")
            break


if __name__ == "__main__":
    play_game()
