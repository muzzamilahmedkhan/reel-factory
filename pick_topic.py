"""Pick a random unused topic from topics.json; track used ones in topics_used.json."""
import json, os, random, sys

BASE = os.path.dirname(os.path.abspath(__file__))
TOPICS = os.path.join(BASE, "topics.json")
USED = os.path.join(BASE, "topics_used.json")

topics = json.load(open(TOPICS, encoding="utf-8"))
used = set()
if os.path.exists(USED):
    used = set(json.load(open(USED, encoding="utf-8")))

available = [t for t in topics if t not in used]
if not available:
    used = set()
    available = topics[:]

topic = random.choice(available)
used.add(topic)
json.dump(sorted(used), open(USED, "w", encoding="utf-8"), indent=1)
print(topic)
os.makedirs(os.path.join(BASE, "reels"), exist_ok=True)
with open(os.path.join(BASE, "reels", "topic.txt"), "w", encoding="utf-8") as f:
    f.write(topic + "\n")
