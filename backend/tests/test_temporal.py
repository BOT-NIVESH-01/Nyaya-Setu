import pytest
from datetime import datetime
from backend.app.models.schemas import LegalDocumentChunk, LegalStatus, TemporalValidity
from backend.app.services.temporal_validator import TemporalValidator

@pytest.fixture
def sample_ipc_doc():
    return LegalDocumentChunk(
        document_id="IPC_302",
        act_name="Indian Penal Code, 1860",
        act_code="IPC",
        section="302",
        title="Murder",
        text="Punishment for murder",
        source="India Code",
        source_url="https://indiacode.nic.in",
        version="1860",
        effective_from="1862-01-01",
        effective_to="2024-06-30",
        status=LegalStatus.SUPERSEDED,
        superseded_by="BNS_SEC_103"
    )

@pytest.fixture
def sample_bns_doc():
    return LegalDocumentChunk(
        document_id="BNS_103",
        act_name="Bharatiya Nyaya Sanhita, 2023",
        act_code="BNS",
        section="103",
        title="Murder",
        text="Punishment for murder",
        source="India Code",
        source_url="https://indiacode.nic.in",
        version="2023",
        effective_from="2024-07-01",
        effective_to=None,
        status=LegalStatus.IN_FORCE
    )

def test_historical_date_validation(sample_ipc_doc, sample_bns_doc):
    # Incident on 15 March 2021
    q_date = datetime(2021, 3, 15)
    
    ipc_val, _ = TemporalValidator.validate_provision(sample_ipc_doc, q_date)
    assert ipc_val == TemporalValidity.VALID

    bns_val, _ = TemporalValidator.validate_provision(sample_bns_doc, q_date)
    assert bns_val == TemporalValidity.PRE_ENACTMENT

def test_current_date_validation(sample_ipc_doc, sample_bns_doc):
    # Incident on 10 August 2024
    q_date = datetime(2024, 8, 10)
    
    ipc_val, _ = TemporalValidator.validate_provision(sample_ipc_doc, q_date)
    assert ipc_val == TemporalValidity.SUPERSEDED

    bns_val, _ = TemporalValidator.validate_provision(sample_bns_doc, q_date)
    assert bns_val == TemporalValidity.VALID

def test_query_date_extraction():
    d1 = TemporalValidator.extract_query_date("The crime occurred on 2021-03-15 in Delhi.")
    assert d1 == datetime(2021, 3, 15)

    d2 = TemporalValidator.extract_query_date("What was the law during 2018 for theft?")
    assert d2 == datetime(2018, 7, 1)

    d3 = TemporalValidator.extract_query_date("Can a person apply for bail today?")
    assert d3 is None
