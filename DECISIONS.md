## a. How does your code choose between competing duties? Point to the relevant function. Explain why it finds the best combination, or give a specific case it can miss.

In `choose_duties`, the planner checks every possible set of up to two legal duties. It rejects sets that assign the same flight twice, then ranks the remaining sets by:

1. Most distinct flights covered
2. Fewest duties used
3. Least total connection waiting time
4. Duty IDs in sorted alphabetical order for deterministic ties

Because it examines every allowed combination, it finds the best one among the supplied proposals, within the configured crew limit.

## b. Create a small example of your own. Change one flight time so the best plan changes. Give the chosen duty IDs before and after, the times that matter, and the rule that forces the switch.

```json
{
    "legs": [
        {
            "id": "A",
            "origin": "X",
            "destination": "Y",
            "depart": 0,
            "arrive": 20
        },
        {
            "id": "B",
            "origin": "Y",
            "destination": "Z",
            "depart": 35,
            "arrive": 90
        }
    ],
    "proposals": {
        "D": [
            "A",
            "B"
        ]
    },
    "updates": [
        {
            "name": "connection-14",
            "leg": "B",
            "depart": 34,
            "arrive": 89
        },
        {
            "name": "span-91",
            "leg": "B",
            "depart": 35,
            "arrive": 91
        }
    ]
}
```

```json
{
    "legs": [
        {
            "id": "A",
            "origin": "S1",
            "destination": "S2",
            "depart": 0,
            "arrive": 10
        },
        {
            "id": "B",
            "origin": "S2",
            "destination": "S3",
            "depart": 25,
            "arrive": 35
        },
        {
            "id": "C",
            "origin": "S3",
            "destination": "S4",
            "depart": 50,
            "arrive": 60
        },
        {
            "id": "D",
            "origin": "S4",
            "destination": "S5",
            "depart": 75,
            "arrive": 85
        }
    ],
    "proposals": {
        "LONG": [
            "B",
            "C",
            "D"
        ],
        "LEFT": [
            "A",
            "B"
        ],
        "RIGHT": [
            "C",
            "D"
        ]
    },
    "updates": []
}
```

## c. Describe one design choice you considered and an alternative you set aside. Name a test from your submission that would catch a mistake in your chosen approach, and explain how.

A design choice is exhaustive combination search rather than a greedy “choose the longest duty first” strategy. A relevant test is named `test_longest_duty_first_would_lose_coverage` in `tests/test_planner.py`.