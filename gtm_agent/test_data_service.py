import unittest

from . import data_service


class UpdateProspectInfoTest(unittest.TestCase):
    def test_update_persists_to_record_and_profile(self):
        prospect_id = "LEAD-39002"
        original_tech_stack = list(data_service.PROSPECTS[prospect_id]["tech_stack"])
        data_service._PROFILES.clear()
        try:
            data_service.save_profile_to_db(
                prospect_id,
                {"prospect_id": prospect_id, "tech_stack": original_tech_stack},
            )
            data_service.update_prospect_info(prospect_id, "Terraform")

            self.assertIn("Terraform", data_service.fetch_tech_stack(prospect_id))
            self.assertIn(
                "Terraform",
                data_service.get_profile_from_db(prospect_id)["prospect_profile"]["tech_stack"],
            )
        finally:
            data_service.PROSPECTS[prospect_id]["tech_stack"] = original_tech_stack
            data_service._PROFILES.pop(prospect_id, None)


if __name__ == "__main__":
    unittest.main()
