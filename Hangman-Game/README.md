# Terminal-Based Hangman

## Phase 1: Project setup and word-list loading

The project files are in the `Hangman-Game` folder:

```text
Hangman-Game/
├── hangman.py
├── words.txt
└── README.md
```

`words.txt` contains the supplied word list, with one word on each line.

`load_words()` reads non-empty lines from `words.txt`. If the file is missing, unreadable, or has no words, it displays a helpful message.

## Phase 2: Random word and hidden-word display

`choose_word()` picks a random word from the loaded file. `display_word()` shows underscores for letters that have not been guessed.

## Phase 3: Guess input validation

`get_guess()` accepts one alphabet letter, converts it to lowercase, and rejects invalid or previously guessed input without returning it.

## Phase 4: Hangman stages and attempt limit

`HANGMAN_STAGES` contains the empty gallows and six progressive incorrect-guess stages. The game loop updates the count after incorrect guesses.

## Phase 5: Complete game

`play_game()` selects a word, tracks guesses and incorrect attempts, displays the game state, and ends with a win or loss message. On a loss, it reveals the secret word.

## Interactive menu

Run the game to open a menu with options to start a game, view instructions, view the current-session scoreboard, or exit. The game uses one mode with a maximum of 6 incorrect guesses and selects words randomly from the full supplied word list. The scoreboard resets when the program exits.

## Hint

During a game, type `hint` at the letter prompt to receive a clue. Words up to 5 letters allow 1 hint, words 6-8 letters allow 2, and words longer than 8 letters allow 3. Hints reveal letter positions but not the complete word, do not use an attempt, and further requests are declined after the limit is reached.

## Gameplay display and score

The game screen shows the title, General Vocabulary category, Standard difficulty, hangman, hidden word, guessed letters, attempts remaining, score, and hint availability. Each correct new letter adds 10 points. The score starts at 0 for each game.

When a game ends, a separate framed victory or defeat screen shows the final hangman art, word, and score.

## Program structure

The game is split into functions for menu display and input, the fixed category and difficulty, word loading and selection, game-state display, guesses, hints, scoring, scoreboard updates, and game flow. Category and difficulty remain fixed because the game uses one mode.

## Python concepts demonstrated

- String methods: `lower()` and `strip()` normalize input and word-list entries; `upper()` formats the title; `replace()` turns the category identifier into a readable label.
- String indexing and iteration build clues and reveal guessed letters; `join()` formats the displayed word and guessed-letter list.
- Control flow uses `if`/`elif`/`else`, `for`/`while`, and `break`/`continue`.
- Lists store words and hangman stages, a set tracks guesses, and dictionaries track scoreboard values.
- Functions divide the program into focused responsibilities, with `main()` controlling the menu.

## Run in VS Code

1. Open the `Hangman-Game` folder in VS Code.
2. Open `hangman.py`.
3. Open **Terminal > New Terminal**.
4. Run `python hangman.py` (or `py hangman.py` on Windows).

The menu starts in the terminal and uses number keys (1-4) for navigation.
