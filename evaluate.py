from app import ask, load

# Expected top passage. None means we expect no match.
cases = [
    ("How many days of annual leave do I get?", "14 days"),
    ("What is the remote work policy?", "Mondays"),
    ("How do I submit expense claims?", "receipt"),
    ("When does the office open?", "8:30"),
    ("Where is orientation?", "204"),
    ("When does the library open?", "9:00 AM"),
    ("How many books can I borrow?", "four"),
    ("How do I reserve study rooms?", "portal"),
    ("How much vacation do I get?", "14 days"),
    ("Where can I park my car?", None),
    ("Is lunch free?", None),
    ("Does the library have a cafe?", None)
]

if __name__ == "__main__":
    load(demo=True)
    correct = 0
    for question, expected in cases:
        hits = ask(question)["sources"]
        if expected is None:
            passed = not hits
        else:
            passed = bool(hits) and expected in hits[0]["text"]
        correct += passed
        print("PASS" if passed else "MISS", question)
    print(f"{correct}/{len(cases)} checks passed")
