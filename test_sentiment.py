import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, '.')
from app import analyze_sentiment

# Test cases
tests = [
    ("not at all good", 1, "negative"),
    ("This is terrible", 1, "negative"),
    ("Worst product ever", 1, "negative"),
    ("Amazing product! Love it!", 5, "positive"),
    ("Great quality, very satisfied", 5, "positive"),
    ("Excellent service", 5, "positive"),
    ("It's okay, nothing special", 3, "neutral"),
    ("Not bad, not great", 3, "neutral"),
    ("Product is broken and useless", 1, "negative"),
    ("Best purchase ever made!", 5, "positive"),
]

print("Testing Sentiment Analysis Model...\n")
passed = 0
failed = 0

for text, rating, expected in tests:
    sentiment, polarity = analyze_sentiment(text, rating)
    status = "PASS" if sentiment == expected else "FAIL"
    
    if sentiment == expected:
        passed += 1
    else:
        failed += 1
    
    print(f"{status} | Rating: {rating}/5 | Expected: {expected:8} | Got: {sentiment:8} | Text: {text}")

print(f"\n{'='*80}")
print(f"Results: {passed} passed, {failed} failed out of {len(tests)} tests")
print(f"{'='*80}")

if failed == 0:
    print("\nAll tests passed! The model is ready to use.")
else:
    print(f"\n{failed} test(s) failed. Model needs adjustment.")
