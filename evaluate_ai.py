
from app import load, ask

print("Loading documents with Local AI...")

load(demo=True, ai=True)

questions = [
    "How many days of annual leave do employees receive?",
    "Can employees work remotely on Wednesdays?",
    "How soon must expense claims be submitted?",
    "Where do new employees attend orientation?",
    "Where can I park my car?"
]

for question in questions:
    print("\n" + "=" * 60)
    print("QUESTION:", question)

    result = ask(question)

    print("ANSWER:", result["answer"])
    print("SOURCES:", len(result["sources"]))

    for source in result["sources"]:
        print(
            source["file"],
            source["location"],
            "Score:", source["score"]
        )

print("\nAI EVALUATION COMPLETED.")
