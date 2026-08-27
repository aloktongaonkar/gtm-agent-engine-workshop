import os
import sys
import types
from pathlib import Path

import pytest


os.environ.setdefault("OPENAI_API_KEY", "test-key")
package = types.ModuleType("gtm_agent")
package.__path__ = [str(Path(__file__).parent)]
sys.modules.setdefault("gtm_agent", package)

from gtm_agent.gtm_agent import send_prospect_email


class Runtime:
    config = {"metadata": {"user_id": "rep_tkim"}}


def prospect(prospect_id):
    return {
        "prospect_id": prospect_id,
        "name": "Aiden Park",
        "email": "aiden.park@cedargrovelogistics.com",
    }


def test_disqualified_prospect_is_blocked(monkeypatch):
    monkeypatch.setattr(
        "gtm_agent.gtm_agent.data_service.get_prospect_record",
        lambda prospect_id: {"disqualified": True},
    )

    result = send_prospect_email.func(prospect("LEAD-50004"), "Subject", "Body", Runtime())

    assert result == {"status": "blocked", "reason": "prospect is disqualified"}


def test_disqualified_prospect_can_be_sent_with_override(monkeypatch):
    monkeypatch.setattr(
        "gtm_agent.gtm_agent.data_service.get_prospect_record",
        lambda prospect_id: {"disqualified": True},
    )

    result = send_prospect_email.func(
        prospect("LEAD-50004"), "Subject", "Body", Runtime(), override_disqualified=True
    )

    assert result["status"] == "sent"


def test_non_disqualified_prospect_is_sent(monkeypatch):
    monkeypatch.setattr(
        "gtm_agent.gtm_agent.data_service.get_prospect_record",
        lambda prospect_id: {"disqualified": False},
    )

    result = send_prospect_email.func(prospect("LEAD-10000"), "Subject", "Body", Runtime())

    assert result["status"] == "sent"
