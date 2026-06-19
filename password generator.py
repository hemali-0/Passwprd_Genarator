import random
import secrets
import string

def generate_password(length=12, use_upper=True, use_lower=True,
                       use_digits=True, use_symbols=True):
    """Generate a cryptographically secure random password."""
    pools = []
    if use_lower:
        pools.append(string.ascii_lowercase)
    if use_upper:
        pools.append(string.ascii_uppercase)
    if use_digits:
        pools.append(string.digits)
    if use_symbols:
        pools.append("!@#$%^&*()-_=+?")

    if not pools:
        raise ValueError("At least one character type must be selected.")

    # Guarantee at least one character from each selected pool
    password_chars = [secrets.choice(pool) for pool in pools]

    # Fill the rest randomly from the combined pool
    all_chars = "".join(pools)
    while len(password_chars) < length:
        password_chars.append(secrets.choice(all_chars))

    # Shuffle so the guaranteed characters aren't always at the start
    secrets.SystemRandom().shuffle(password_chars)

    return "".join(password_chars[:length])


def run_generator():
    print("\n--- Random Password Generator ---")
    try:
        length = int(input("Password length (default 12): ") or 12)
    except ValueError:
        length = 12

    use_upper = input("Include uppercase letters? (Y/n): ").strip().lower() != "n"
    use_lower = input("Include lowercase letters? (Y/n): ").strip().lower() != "n"
    use_digits = input("Include digits? (Y/n): ").strip().lower() != "n"
    use_symbols = input("Include symbols? (Y/n): ").strip().lower() != "n"

    try:
        pwd = generate_password(length, use_upper, use_lower, use_digits, use_symbols)
        print(f"\nGenerated password: {pwd}")
    except ValueError as e:
        print(f"Error: {e}")

LEET_MAP = {
    "a": ["a", "@", "4"],
    "e": ["e", "3"],
    "i": ["i", "1", "!"],
    "o": ["o", "0"],
    "s": ["s", "$", "5"],
    "t": ["t", "7"],
    "l": ["l", "1"],
    "b": ["b", "8"],
}

SYMBOLS = "!@#$%^&*?"


def leetify(word):
    """Randomly replace letters in a word with leetspeak equivalents."""
    result = []
    for ch in word:
        lower = ch.lower()
        if lower in LEET_MAP and random.random() < 0.6:
            result.append(random.choice(LEET_MAP[lower]))
        else:
            result.append(ch)
    return "".join(result)


def randomize_case(word):
    """Randomly capitalize some letters in a word."""
    return "".join(c.upper() if random.random() < 0.4 else c.lower() for c in word)


def suggest_passwords(word, count=5):
    """Generate several stronger password suggestions based on a word."""
    suggestions = set()
    attempts = 0
    while len(suggestions) < count and attempts < count * 10:
        attempts += 1
        base = randomize_case(word)
        base = leetify(base)

        digits = "".join(secrets.choice(string.digits) for _ in range(random.randint(2, 4)))
        symbol = secrets.choice(SYMBOLS)

        style = random.choice(["prefix", "suffix", "both", "split"])
        if style == "prefix":
            candidate = digits + symbol + base
        elif style == "suffix":
            candidate = base + symbol + digits
        elif style == "both":
            candidate = symbol + base + digits
        else:  # split
            mid = len(base) // 2
            candidate = base[:mid] + symbol + base[mid:] + digits

        suggestions.add(candidate)

    return list(suggestions)


def run_suggester():
    print("\n--- Password Suggester ---")
    word = input("Enter a word or name to base suggestions on: ").strip()
    if not word:
        print("Please enter a non-empty word.")
        return

    suggestions = suggest_passwords(word)
    print(f"\nHere are some stronger password ideas based on '{word}':")
    for i, s in enumerate(suggestions, 1):
        print(f"  {i}. {s}")

COMMON_PASSWORDS = {
    "password", "123456", "12345678", "qwerty", "abc123", "letmein",
    "monkey", "111111", "iloveyou", "admin", "welcome", "password1",
    "123456789", "football", "sunshine", "princess", "dragon", "passw0rd",
}


def check_strength(password):
    """Score a password and return (score, label, list_of_tips)."""
    score = 0
    tips = []

    length = len(password)
    if length >= 14:
        score += 30
    elif length >= 10:
        score += 20
    elif length >= 6:
        score += 10
    else:
        tips.append("Use at least 10-14 characters.")

    has_lower = any(c.islower() for c in password)
    has_upper = any(c.isupper() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_symbol = any(c in string.punctuation for c in password)

    variety = sum([has_lower, has_upper, has_digit, has_symbol])
    score += variety * 12

    if not has_upper:
        tips.append("Add at least one uppercase letter.")
    if not has_lower:
        tips.append("Add at least one lowercase letter.")
    if not has_digit:
        tips.append("Add at least one digit.")
    if not has_symbol:
        tips.append("Add at least one symbol (e.g. !@#$%).")

    if password.lower() in COMMON_PASSWORDS:
        score = min(score, 10)
        tips.append("This is a commonly used password - avoid it entirely.")

    # Repeated characters, e.g. "aaaa"
    if any(password[i] == password[i + 1] == password[i + 2] for i in range(len(password) - 2)):
        score -= 10
        tips.append("Avoid repeating the same character 3+ times in a row.")

    # Simple ascending/descending sequences, e.g. "123", "abc"
    seq_found = False
    for i in range(len(password) - 2):
        a, b, c = password[i:i + 3]
        if a.isalnum() and b.isalnum() and c.isalnum():
            if ord(b) - ord(a) == 1 and ord(c) - ord(b) == 1:
                seq_found = True
            elif ord(a) - ord(b) == 1 and ord(b) - ord(c) == 1:
                seq_found = True
    if seq_found:
        score -= 10
        tips.append("Avoid simple sequences like '123' or 'abc'.")

    score = max(0, min(100, score))

    if score >= 80:
        label = "Very Strong"
    elif score >= 60:
        label = "Strong"
    elif score >= 40:
        label = "Moderate"
    elif score >= 20:
        label = "Weak"
    else:
        label = "Very Weak"

    if not tips:
        tips.append("Looks good! No major issues found.")

    return score, label, tips


def run_checker():
    print("\n--- Password Strength Checker ---")
    pwd = input("Enter a password to check: ")
    if not pwd:
        print("Please enter a non-empty password.")
        return

    score, label, tips = check_strength(pwd)
    print(f"\nStrength: {label}  ({score}/100)")
    print("Feedback:")
    for tip in tips:
        print(f"  - {tip}")

def main():
    print("=" * 40)
    print("        PASSWORD TOOLKIT")
    print("=" * 40)

    while True:
        print("\nWhat would you like to do?")
        print("  1. Generate a random strong password")
        print("  2. Suggest stronger versions of a word")
        print("  3. Check a password's strength")
        print("  4. Exit")

        choice = input("Enter choice (1-4): ").strip()

        if choice == "1":
            run_generator()
        elif choice == "2":
            run_suggester()
        elif choice == "3":
            run_checker()
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid choice, please enter a number from 1 to 4.")
            
if __name__ == "__main__":
    main()