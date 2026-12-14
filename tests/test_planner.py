import unittest

from planner import InputError, create_plans, parse_input, validate_plan


def flight(leg_id, origin, destination, depart, arrive):
    return {"id": leg_id, "origin": origin, "destination": destination,
            "depart": depart, "arrive": arrive}


class PlannerTests(unittest.TestCase):
    def test_assignment_example_replans_after_update(self):
        data = parse_input({
            "legs": [flight("L1", "A", "B", 0, 20), flight("L2", "B", "C", 35, 55),
                     flight("L3", "C", "D", 70, 90), flight("L4", "X", "Y", 8, 30),
                     flight("L5", "Y", "Z", 45, 65)],
            "proposals": {"P1": ["L1", "L2", "L3"], "P2": ["L1", "L2"],
                          "P3": ["L2", "L3"], "P4": ["L4", "L5"]},
            "updates": [{"name": "delay-L3", "leg": "L3", "depart": 70, "arrive": 95}],
        })
        plans = create_plans(data)
        self.assertCountEqual(plans[0]["selected"], ["P1", "P4"])
        self.assertCountEqual(plans[1]["selected"], ["P2", "P4"])
        self.assertEqual(plans[1]["uncovered"], ["L3"])

    def test_exact_connection_and_span_boundaries_are_legal(self):
        data = parse_input({
            "legs": [flight("A", "X", "Y", 0, 20), flight("B", "Y", "Z", 35, 90)],
            "proposals": {"D": ["A", "B"]}, "updates": [],
        })
        self.assertEqual(create_plans(data)[0]["selected"], ["D"])

    def test_longest_duty_first_would_lose_coverage(self):
        data = parse_input({
            "legs": [flight("A", "X", "A", 0, 10), flight("B", "A", "B", 25, 35),
                     flight("C", "C", "D", 0, 10), flight("D", "D", "E", 25, 35)],
            "proposals": {"LONG": ["A", "B"], "LEFT": ["A"], "RIGHT": ["C", "D"]},
            "updates": [],
        })
        plan = create_plans(data)[0]
        self.assertEqual(set(plan["selected"]), {"LEFT", "RIGHT"})
        self.assertEqual(plan["uncovered"], ["B"])

    def test_validator_rejects_duty_that_became_illegal(self):
        data = parse_input({
            "legs": [flight("A", "X", "Y", 0, 20), flight("B", "Y", "Z", 35, 55)],
            "proposals": {"D": ["A", "B"]},
            "updates": [{"name": "delay", "leg": "B", "depart": 34, "arrive": 54}],
        })
        timetable = {leg.id: leg for leg in data.legs}
        timetable["B"] = type(data.legs[1])("B", "Y", "Z", 34, 54)
        proposed = {"snapshot": "delay", "selected": ["D"], "uncovered": [], "status": "COMPLETE"}
        valid, errors = validate_plan(proposed, "delay", timetable, data.proposals)
        self.assertFalse(valid)
        self.assertTrue(any("connection" in error for error in errors))

    def test_empty_timetable_is_complete(self):
        data = parse_input({"legs": [], "proposals": {}, "updates": []})
        self.assertEqual(create_plans(data)[0]["status"], "COMPLETE")
        self.assertEqual(create_plans(data)[0]["uncovered"], [])

    def test_update_changes_are_cumulative(self):
        data = parse_input({
            "legs": [flight("A", "X", "Y", 0, 10)], "proposals": {"D": ["A"]},
            "updates": [{"name": "first", "leg": "A", "depart": 2, "arrive": 12},
                        {"name": "second", "leg": "A", "depart": 3, "arrive": 13}],
        })
        self.assertEqual([p["snapshot"] for p in create_plans(data)], ["base", "first", "second"])

    def test_invalid_input_has_a_clear_error(self):
        with self.assertRaisesRegex(InputError, "depart must be earlier"):
            parse_input({"legs": [flight("A", "X", "Y", 15, 15)], "proposals": {}, "updates": []})


if __name__ == "__main__":
    unittest.main()
