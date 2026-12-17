"""Run: python3 -m unittest discover -s tools -p 'test_popsim.py'."""
import datetime as dt
import unittest

import popsim


class PopulationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.populations, cls.schedules, cls.policies, cls.unify_day = popsim.load_scenario()

    def test_existing_rewards_and_duration_split(self):
        expected_permanent = {'KOR': {2, 4, 8}, 'KPR': {1, 5, 11}}
        self.assertEqual(len(self.policies), 19)
        for tag, count in [('KOR', 8), ('KPR', 11)]:
            for i in range(1, count + 1):
                acquired, expires, value = self.policies[f'{tag}_population_boom_{i}']
                self.assertEqual(value, 2.5)
                self.assertEqual(acquired, 35 + 70 * (i - 1))
                self.assertEqual(expires, None if i in expected_permanent[tag] else acquired + 1024)

    def test_activation_expiry_and_stacking(self):
        schedule = [(35, 1059, 2.5), (105, None, 2.5)]
        for day, expected in [(34, 0), (35, 2.5), (104, 2.5), (105, 5),
                              (1058, 5), (1059, 2.5), (10000, 2.5)]:
            with self.subTest(day=day):
                self.assertEqual(popsim.active_modifier(schedule, day), expected)

    def test_monthly_ticks_and_controller_change(self):
        initial = {'KOR': 100., 'KPR': 100.}
        schedules = {'KOR': [(0, None, 2.5)], 'KPR': [(0, None, 5.)]}
        end = dt.date(1936, 3, 1)
        result = popsim.sim(initial, schedules, unify_day=60, end=end)
        self.assertAlmostEqual(result['KOR'], 100 * (1 + popsim.BASE * 3.5) ** 2)
        self.assertAlmostEqual(result['KPR'], 100 * (1 + popsim.BASE * 6) * (1 + popsim.BASE * 3.5))
        self.assertEqual(initial, {'KOR': 100., 'KPR': 100.})
        self.assertEqual(popsim.sim(initial, schedules, end=dt.date(1936, 1, 31)), initial)

    def test_population_benchmarks(self):
        self.assertEqual(self.populations, {'KOR': 16812514, 'KPR': 6774200})
        self.assertEqual(popsim.START + dt.timedelta(days=self.unify_day), dt.date(1938, 3, 16))
        for day, expected in [(self.unify_day, 68989075), (None, 74832299)]:
            result = popsim.sim(self.populations, self.schedules, day)
            self.assertAlmostEqual(sum(result.values()), expected, delta=1)


if __name__ == '__main__':
    unittest.main()
