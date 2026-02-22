from unittest.mock import patch

from aperio.navigator.generic import GenericAdapter


def test_generic_detect_always_true():
    assert GenericAdapter().detect("https://anything.com") is True


def test_generic_extract_fields():
    adapter = GenericAdapter()
    with patch("aperio.navigator.generic.LLMClient") as MockLLM:
        MockLLM.return_value.complete_json.return_value = [
            {"id": "name", "label": "Full Name", "type": "text", "required": True},
        ]
        fields = adapter.extract_fields("<form><input id='name'></form>")
    assert len(fields) == 1
    assert fields[0]["label"] == "Full Name"


def test_generic_page_type():
    adapter = GenericAdapter()
    assert adapter.get_page_type("<div>Upload your resume</div>") == "upload"
    assert adapter.get_page_type("<div>Work History</div>") == "work_history"
    assert adapter.get_page_type("<div>Education and Degree</div>") == "education"
    assert adapter.get_page_type("<div>Review and Submit</div>") == "review"
    assert adapter.get_page_type("<div>Enter your name</div>") == "basic_info"


def test_generic_next_action():
    adapter = GenericAdapter()
    assert adapter.get_next_action("<button>Next</button>") is not None
    assert adapter.get_next_action("<button>Save & Continue</button>") is not None
    assert adapter.get_next_action("<div>no button</div>") is None
