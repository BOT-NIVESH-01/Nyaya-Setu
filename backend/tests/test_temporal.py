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


def _make_statute(doc_id, act_name, act_code, section, effective_from, effective_to, status, superseded_by=None):
    return LegalDocumentChunk(
        document_id=doc_id,
        act_name=act_name,
        act_code=act_code,
        section=section,
        title=f"Section {section}",
        text="Statutory provision text",
        source="India Code",
        source_url="https://indiacode.nic.in",
        version="Test",
        effective_from=effective_from,
        effective_to=effective_to,
        status=status,
        superseded_by=superseded_by,
    )


def test_copra_1986_to_2019_transition_boundary():
    copra_1986 = _make_statute(
        "COPRA_1986_SEC_11", "Consumer Protection Act, 1986", "COPRA_1986",
        "11", "1987-04-15", "2020-07-19", LegalStatus.SUPERSEDED, "COPRA_2019_SEC_34"
    )
    copra_2019 = _make_statute(
        "COPRA_2019_SEC_34", "Consumer Protection Act, 2019", "COPRA_2019",
        "34", "2020-07-20", None, LegalStatus.IN_FORCE
    )

    last_old_day = datetime(2020, 7, 19)
    assert TemporalValidator.validate_provision(copra_1986, last_old_day)[0] == TemporalValidity.VALID
    assert TemporalValidator.validate_provision(copra_2019, last_old_day)[0] == TemporalValidity.PRE_ENACTMENT

    first_new_day = datetime(2020, 7, 20)
    assert TemporalValidator.validate_provision(copra_1986, first_new_day)[0] == TemporalValidity.SUPERSEDED
    assert TemporalValidator.validate_provision(copra_2019, first_new_day)[0] == TemporalValidity.VALID


def test_iea_to_bsa_transition_boundary():
    iea = _make_statute(
        "IEA_SEC_65B", "Indian Evidence Act, 1872", "IEA",
        "65B", "1872-09-01", "2024-06-30", LegalStatus.SUPERSEDED, "BSA_SEC_63"
    )
    bsa = _make_statute(
        "BSA_SEC_63", "Bharatiya Sakshya Adhiniyam, 2023", "BSA",
        "63", "2024-07-01", None, LegalStatus.IN_FORCE
    )

    assert TemporalValidator.validate_provision(iea, datetime(2024, 6, 30))[0] == TemporalValidity.VALID
    assert TemporalValidator.validate_provision(bsa, datetime(2024, 6, 30))[0] == TemporalValidity.PRE_ENACTMENT

    assert TemporalValidator.validate_provision(iea, datetime(2024, 7, 1))[0] == TemporalValidity.SUPERSEDED
    assert TemporalValidator.validate_provision(bsa, datetime(2024, 7, 1))[0] == TemporalValidity.VALID


def test_it_act_2008_amendment_boundary():
    it_66d = _make_statute(
        "IT_ACT_SEC_66D", "Information Technology Act, 2000", "IT_ACT",
        "66D", "2009-10-27", None, LegalStatus.IN_FORCE
    )
    assert TemporalValidator.validate_provision(it_66d, datetime(2009, 10, 26))[0] == TemporalValidity.PRE_ENACTMENT
    assert TemporalValidator.validate_provision(it_66d, datetime(2009, 10, 27))[0] == TemporalValidity.VALID


def test_undated_query_status_and_ranking(sample_ipc_doc, sample_bns_doc):
    assert TemporalValidator.validate_provision(sample_ipc_doc, None)[0] == TemporalValidity.SUPERSEDED
    assert TemporalValidator.validate_provision(sample_bns_doc, None)[0] == TemporalValidity.VALID

    from backend.app.models.schemas import ScoredEvidence
    ev_list = [
        ScoredEvidence(document=sample_bns_doc, rerank_score=0.95),
        ScoredEvidence(document=sample_ipc_doc, rerank_score=0.70),
    ]
    ranked, resolved = TemporalValidator.filter_and_rank_evidence(
        ev_list, "What law applied on 15 March 2021?"
    )
    assert resolved == "2021-03-15"
    assert ranked[0].document.act_code == "IPC"
    assert ranked[0].temporal_validity == TemporalValidity.VALID
