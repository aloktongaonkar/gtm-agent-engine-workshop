import importlib
from pathlib import Path
import sys
import types
import unittest


class ProspectToolPrivacyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        package = types.ModuleType("gtm_agent")
        package.__path__ = [str(Path(__file__).resolve().parent)]
        sys.modules["gtm_agent"] = package
        dotenv = types.ModuleType("dotenv")
        dotenv.load_dotenv = lambda **_: None
        sys.modules["dotenv"] = dotenv

        pydantic = types.ModuleType("pydantic")

        class BaseModel:
            def model_dump(self):
                return self.__dict__

        pydantic.BaseModel = BaseModel
        sys.modules["pydantic"] = pydantic

        langchain = types.ModuleType("langchain")
        tools = types.ModuleType("langchain.tools")
        tools.tool = lambda function: function
        tools.ToolRuntime = object
        langchain.tools = tools
        sys.modules["langchain"] = langchain
        sys.modules["langchain.tools"] = tools

        langchain_openai = types.ModuleType("langchain_openai")

        class ChatOpenAI:
            def __init__(self, **_):
                pass

            def with_structured_output(self, _):
                return self

        langchain_openai.ChatOpenAI = ChatOpenAI
        sys.modules["langchain_openai"] = langchain_openai

        deepagents = types.ModuleType("deepagents")
        deepagents.create_deep_agent = lambda **_: object()
        sys.modules["deepagents"] = deepagents

        cls.data_service = types.ModuleType("gtm_agent.data_service")
        cls.data_service.REP_IDS = []
        cls.data_service.get_prospect_record = lambda prospect_id: cls.records[prospect_id]
        cls.data_service.get_profile_from_db = lambda prospect_id: {"prospect_profile": None}
        cls.data_service.fetch_engagement_history = lambda prospect_id: cls.records[prospect_id]["engagement_history"]
        cls.data_service.fetch_account_details = lambda prospect_id: cls.records[prospect_id]["account_details"]
        cls.data_service.fetch_tech_stack = lambda prospect_id: cls.records[prospect_id]["tech_stack"]
        cls.data_service.save_profile_to_db = cls.save_profile
        sys.modules["gtm_agent.data_service"] = cls.data_service

        cls.records = importlib.import_module("gtm_agent.gtm_records").PROSPECTS
        cls.module = importlib.import_module("gtm_agent.gtm_agent")
        cls.persisted = {}

    @classmethod
    def save_profile(cls, prospect_id, profile):
        cls.persisted[prospect_id] = profile
        return {"saved": True}

    def setUp(self):
        self.persisted.clear()

    def test_prospect_tools_and_persistence_exclude_billing_fields(self):
        forbidden = {
            "billing_qualification",
            "tax_id",
            "date_of_birth",
            "card_on_file",
            "credit_check_ref",
        }
        for prospect_id in self.records:
            contact = self.module.get_prospect(prospect_id)["prospect"]
            profile = self.module.build_prospect_profile(prospect_id)["prospect_profile"]
            self.assertTrue(forbidden.isdisjoint(contact))
            self.assertTrue(forbidden.isdisjoint(profile))
            self.assertTrue(forbidden.isdisjoint(self.persisted[prospect_id]))


if __name__ == "__main__":
    unittest.main()
