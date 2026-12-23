import unittest
import pandas as pd
from analytics.model import clean, CAT, NUM


class Audit(unittest.TestCase):
    def test_unique(self):
        df = clean(pd.read_csv("HR_Analytics.csv"))
        self.assertEqual(len(df), 1470)
        self.assertEqual(df.Attrition.eq("Yes").sum(), 237)
        self.assertFalse(set(CAT+NUM) & {"EmpID", "Gender", "Attrition", "Age"})

    def test_conflict(self):
        frame = pd.read_csv("HR_Analytics.csv").iloc[[0,0]].reset_index(drop=True)
        frame.loc[1,"Attrition"] = "Yes" if frame.loc[0,"Attrition"] == "No" else "No"
        with self.assertRaises(ValueError):
            clean(frame)
