import os
import unittest
from datetime import date

# Set the test DB path before importing the database module
os.environ["SQLITE_DB_PATH"] = "test_credits.db"

from utils.db import CreditRecord, push_programs_to_db, db_session, engine, Base
from utils.models import CreditProgram


class TestSQLiteIntegration(unittest.TestCase):
    def setUp(self):
        # Ensure database starts clean
        self.cleanup()

    def tearDown(self):
        # Clean up database after each test
        self.cleanup()

    def cleanup(self):
        # Close connection pool to release database file locks on Windows/Linux
        engine.dispose()
        if os.path.exists("test_credits.db"):
            try:
                os.remove("test_credits.db")
            except Exception as e:
                print(f"Error removing test database file: {e}")

    def test_db_upsert_and_deduplication(self):
        # 1. Prepare initial scraped data
        p1 = CreditProgram(
            provider="Google",
            program_name="Google Cloud Startups",
            category="cloud",
            credit_amount="100k",
            validity="1 year",
            eligibility="Seed startup",
            requires_vc="No",
            apply_url="https://google.com",
            notes="great program",
            source_site="seed",
        )
        p2 = CreditProgram(
            provider="AWS  ",  # Extra spaces to test stripping/matching
            program_name="  AWS Activate",
            category="cloud",
            credit_amount="50k",
            validity="2 years",
            eligibility="VC backed",
            requires_vc="Yes",
            apply_url="https://aws.com",
            notes="industry standard",
            source_site="web",
        )

        # 2. Push initial records
        push_programs_to_db([p1, p2])

        # Verify insertion
        with db_session() as session:
            records = session.query(CreditRecord).all()
            self.assertEqual(len(records), 2)

            r1 = (
                session.query(CreditRecord)
                .filter_by(dedup_key="google::google cloud startups")
                .first()
            )
            self.assertIsNotNone(r1)
            self.assertEqual(r1.provider, "Google")
            self.assertEqual(r1.credit_amount, "100k")
            self.assertEqual(r1.first_seen, date.today())
            self.assertEqual(r1.last_updated, date.today())

            r2 = (
                session.query(CreditRecord)
                .filter_by(dedup_key="aws::aws activate")
                .first()
            )
            self.assertIsNotNone(r2)
            self.assertEqual(r2.provider, "AWS  ")  # preserved original formatting
            self.assertEqual(r2.credit_amount, "50k")

        # 3. Prepare updated and new scraped data
        # p2's credit amount is updated
        p2_updated = CreditProgram(
            provider="AWS  ",
            program_name="  AWS Activate",
            category="cloud",
            credit_amount="150k",  # Changed from 50k to 150k
            validity="2 years",
            eligibility="VC backed",
            requires_vc="Yes",
            apply_url="https://aws.com/updated",  # Changed apply_url
            notes="updated notes",
            source_site="web",
        )
        # p3 is a completely new record
        p3 = CreditProgram(
            provider="Azure",
            program_name="Microsoft for Startups",
            category="cloud",
            credit_amount="150k",
            validity="1 year",
            eligibility="All startups",
            requires_vc="No",
            apply_url="https://azure.com",
            notes="azure program",
            source_site="web",
        )

        # Push updated data
        push_programs_to_db([p1, p2_updated, p3])

        # Verify database contents post-upsert
        with db_session() as session:
            records = session.query(CreditRecord).all()
            self.assertEqual(len(records), 3)  # Total 3 records in DB now

            # Ensure AWS was updated and not duplicated
            r2_check = (
                session.query(CreditRecord)
                .filter_by(dedup_key="aws::aws activate")
                .first()
            )
            self.assertIsNotNone(r2_check)
            self.assertEqual(r2_check.credit_amount, "150k")
            self.assertEqual(r2_check.apply_url, "https://aws.com/updated")
            self.assertEqual(r2_check.notes, "updated notes")

            # Ensure Azure was newly inserted
            r3_check = (
                session.query(CreditRecord)
                .filter_by(dedup_key="azure::microsoft for startups")
                .first()
            )
            self.assertIsNotNone(r3_check)
            self.assertEqual(r3_check.provider, "Azure")
            self.assertEqual(r3_check.credit_amount, "150k")
            self.assertEqual(r3_check.first_seen, date.today())


if __name__ == "__main__":
    unittest.main()
