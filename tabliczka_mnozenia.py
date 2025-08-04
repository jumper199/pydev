import random
from collections import defaultdict

# Tworzymy wszystkie możliwe pary (a, b) dla mnożenia od 1 do 10
examples = [(a, b) for a in range(1, 11) for b in range(1, 11)]

# Słownik do zliczania błędów dla każdego przykładu
mistakes = defaultdict(int)

# Lista pytań do zadania (na początku wszystkie)
pending = examples.copy()

print("Odpowiedz na pytania z tabliczki mnożenia (1-100). Wpisz 'q' aby zakończyć.")

while pending:
    # Sortujemy po liczbie błędów, żeby najpierw pytać o najtrudniejsze
    pending.sort(key=lambda x: -mistakes[x])
    a, b = random.choice(pending[:max(5, len(pending)//3)])  # losujemy z najtrudniejszych
    answer = input(f"Ile to {a} x {b}? ")
    if answer.lower() == 'q':
        break
    try:
        if int(answer) == a * b:
            print("Dobrze!\n")
            if (a, b) in pending:
                pending.remove((a, b))
        else:
            print(f"Źle! Prawidłowa odpowiedź: {a * b}\n")
            mistakes[(a, b)] += 1
    except ValueError:
        print("Podaj liczbę lub 'q' aby zakończyć.\n")

if mistakes:
    print("\nTwoje najczęstsze błędy:")
    for (a, b), count in sorted(mistakes.items(), key=lambda x: -x[1]):
        if count > 0:
            print(f"{a} x {b}: {count} błędów")
else:
    print("\nNie popełniłeś żadnych błędów!")
