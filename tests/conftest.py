"""Fixtures compartilhadas."""

from __future__ import annotations

import pytest
from src.application.demo_data import demo_cover_letter, demo_proposal, demo_report, demo_resume
from src.domain.enums import Locale


@pytest.fixture
def resume_pt():
    return demo_resume(Locale.PT_BR)


@pytest.fixture
def resume_en():
    return demo_resume(Locale.EN_US)


@pytest.fixture
def cover_letter_pt():
    return demo_cover_letter(Locale.PT_BR)


@pytest.fixture
def proposal_pt():
    return demo_proposal(Locale.PT_BR)


@pytest.fixture
def report_pt():
    return demo_report(Locale.PT_BR)
