from datetime import datetime
import tempfile
from unittest.mock import MagicMock, patch

import pytest
import requests

import parseur


@patch("parseur.client.requests.get")
def test_list_documents(mock_request, document_list_data):
    # Mock response for the paginated endpoint
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = document_list_data
    mock_request.return_value = mock_response

    # Test parameters
    mailbox_id = 123
    search = "invoice"
    order_by = parseur.DocumentOrderKey.PROCESSED
    ascending = False
    with_result = True
    received_after = datetime(2025, 7, 1, 15, 30)
    received_before = datetime(2025, 7, 2, 8, 0)

    result = list(
        parseur.Document.list(
            mailbox_id=mailbox_id,
            search=search,
            order_by=order_by,
            ascending=ascending,
            received_after=received_after,
            received_before=received_before,
            with_result=with_result,
        )
    )

    # Check that request was made
    assert mock_request.called

    # Extract the URL and query
    args, kwargs = mock_request.call_args
    url = args[0]
    assert url.startswith(f"https://api.parseur.com/parser/{mailbox_id}/document_set")

    # Query parameters
    params = kwargs.get("params")
    assert params is not None

    # Assert all expected parameters are present and correctly encoded
    assert params["search"] == search
    assert params["ordering"] == "-processed"  # because ascending=False
    assert params["with_result"] == "true"
    assert params["received_after"] == "2025-07-01"
    assert params["received_before"] == "2025-07-02"

    assert len(result) == len(document_list_data["results"])
    doc1 = result[0]
    assert doc1.id == doc1["id"] == 2885

    assert doc1.id == doc1["id"] == 2885
    assert doc1.name == doc1["name"] == "scan_philippe.lipack_2025-07-23-11-46-09.pdf"

    assert doc1.status == doc1["status"] == "PARSEDOK"
    assert doc1.status_source == doc1["status_source"] == "AI"

    assert (
        doc1.received
        == doc1["received"]
        == datetime.fromisoformat("2025-07-31T03:09:13.398385+00:00")
    )
    assert (
        doc1.processed
        == doc1["processed"]
        == datetime.fromisoformat("2025-07-31T03:11:15.107217+00:00")
    )

    assert doc1.ai_credits_used == doc1["ai_credits_used"] == 4
    assert doc1.credits_used == doc1["credits_used"] == 4

    assert doc1.is_ai_ready == doc1["is_ai_ready"] is True
    assert doc1.is_ocr_ready == doc1["is_ocr_ready"] is True
    assert doc1.is_processable == doc1["is_processable"] is True
    assert doc1.is_split == doc1["is_split"] is False
    assert doc1.is_splittable == doc1["is_splittable"] is True

    assert doc1.parser == doc1["parser"] == 120
    assert doc1.template == doc1["template"] is None

    assert doc1.attached_to == doc1["attached_to"] is None

    assert (
        doc1.csv_download_url
        == doc1["csv_download_url"]
        == (
            "https://api.parseur.com/document/NUXbecvwY3Xc3J_IMatZsCP1x4x2lwstowfPfhpUayD94ebAcye3qMCqXG0kkq2U/"
            "result/scan_philippe.lipack_2025-07-23-11-46-09.pdf.csv"
        )
    )
    assert (
        doc1.json_download_url
        == doc1["json_download_url"]
        == (
            "https://api.parseur.com/document/NUXbecvwY3Xc3J_IMatZsCP1x4x2lwstowfPfhpUayD94ebAcye3qMCqXG0kkq2U/"
            "result/scan_philippe.lipack_2025-07-23-11-46-09.pdf.json"
        )
    )
    assert (
        doc1.xls_download_url
        == doc1["xls_download_url"]
        == (
            "https://api.parseur.com/document/NUXbecvwY3Xc3J_IMatZsCP1x4x2lwstowfPfhpUayD94ebAcye3qMCqXG0kkq2U/"
            "result/scan_philippe.lipack_2025-07-23-11-46-09.pdf.xlsx"
        )
    )
    assert (
        doc1.original_document_url
        == doc1["original_document_url"]
        == (
            "https://api.parseur.com/document/NUXbecvwY3Xc3J_IMatZsCP1x4x2lwstowfPfhpUayD94ebAcye3qMCqXG0kkq2U/"
            "scan_philippe.lipack_2025-07-23-11-46-09.pdf"
        )
    )
    assert (
        doc1.ocr_ready_url
        == doc1["ocr_ready_url"]
        == (
            "https://api.parseur.com/document/NUXbecvwY3Xc3J_IMatZsCP1x4x2lwstowfPfhpUayD94ebAcye3qMCqXG0kkq2U/"
            "ocr_ready/scan_philippe.lipack_2025-07-23-11-46-09.pdf"
        )
    )


@patch("parseur.client.Client.request")
def test_retrieve_document(mock_request, document_data):
    mock_request.return_value = document_data

    doc = parseur.Document.retrieve(2885)

    mock_request.assert_called_once_with("GET", "/document/2885", api_key=None)

    assert doc.id == doc["id"] == 2885
    assert doc.name == doc["name"] == "scan_philippe.lipack_2025-07-23-11-46-09.pdf"
    assert doc.status == doc["status"] == "PARSEDOK"
    assert doc.status_source == doc["status_source"] == "AI"
    assert doc.parser == doc["parser"] == 120
    assert doc.template == doc["template"] is None

    assert doc.processed.isoformat().startswith("2025-07-31")
    assert doc.received.isoformat().startswith("2025-07-31")

    assert doc.credits_used == doc["credits_used"] == 4
    assert doc.ai_credits_used == doc["ai_credits_used"] == 4

    assert doc.is_ai_ready == doc["is_ai_ready"] is True
    assert doc.is_ocr_ready == doc["is_ocr_ready"] is True
    assert doc.is_processable == doc["is_processable"] is True
    assert doc.is_split == doc["is_split"] is False
    assert doc.is_splittable == doc["is_splittable"] is True

    assert doc.attached_to == doc["attached_to"] is None

    assert doc.original_document_url.endswith(".pdf")
    assert doc.csv_download_url.endswith(".csv")
    assert doc.json_download_url.endswith(".json")
    assert doc.xls_download_url.endswith(".xlsx")


@patch("parseur.client.Client.request")
def test_skip_document(mock_request, document_data):
    mock_request.return_value = document_data

    doc = parseur.Document.skip(2885)

    mock_request.assert_called_once_with("POST", "/document/2885/skip", api_key=None)
    assert doc.id == doc["id"] == 2885
    assert doc.name == doc["name"] == "scan_philippe.lipack_2025-07-23-11-46-09.pdf"


@patch("parseur.client.Client.request")
def test_reprocess_document(mock_request, document_notification_data):
    mock_request.return_value = document_notification_data

    notifications = parseur.Document.reprocess(2885)

    mock_request.assert_called_once_with("POST", "/document/2885/process", api_key=None)
    assert notifications["info"] == ["Document is being processed. Please wait."]


@patch("parseur.client.Client.request")
def test_copy_document(mock_request, document_notification_data):
    mock_request.return_value = document_notification_data

    notifications = parseur.Document.copy(2885, 120)

    mock_request.assert_called_once_with(
        "POST", "/document/2885/copy/120", api_key=None
    )
    assert notifications["info"] == ["Document is being processed. Please wait."]


@patch("parseur.client.Client.request")
def test_split_document(mock_request, document_notification_data):
    mock_request.return_value = document_notification_data

    notifications = parseur.Document.split(2885)

    mock_request.assert_called_once_with("POST", "/document/2885/split", api_key=None)
    assert notifications["info"] == ["Document is being processed. Please wait."]


@patch("parseur.client.Client.request")
def test_reverse_split_document(mock_request, document_notification_data):
    mock_request.return_value = document_notification_data

    notifications = parseur.Document.reverse_split(2885)

    mock_request.assert_called_once_with(
        "POST", "/document/2885/reverse_split", api_key=None
    )
    assert notifications["info"] == ["Document is being processed. Please wait."]


@patch("parseur.client.Client.request")
def test_delete_document(mock_request):
    parseur.Document.delete(2885)

    mock_request.assert_called_once_with("DELETE", "/document/2885", api_key=None)


@patch("parseur.client.Client.request")
def test_upload_text_returns_document(mock_request, document_upload_text_data):
    mock_request.return_value = document_upload_text_data
    result = parseur.Document.upload_text(
        recipient="inbox@robot.parseur.com",
        subject="Test Subject",
        sender="me@ex.com",
        body_html="<b>Hello</b>",
        body_plain="Hello",
    )

    mock_request.assert_called_once()
    method, url = mock_request.call_args[0]
    payload = mock_request.call_args[1]["json"]

    assert method == "POST"
    assert url == "/email"

    assert payload["recipient"] == "inbox@robot.parseur.com"
    assert payload["subject"] == "Test Subject"
    assert payload["from"] == "me@ex.com"
    assert payload["body_html"] == "<b>Hello</b>"
    assert payload["body_plain"] == "Hello"

    assert result["message"] == result.message == "OK"
    assert (
        result["DocumentID"] == result.DocumentID == "753ec679789a4b1ebea629f630db6f29"
    )


@patch("parseur.client.Client.request")
def test_upload_file_returns_document(mock_request, document_upload_file_data):
    mock_request.return_value = document_upload_file_data

    with tempfile.NamedTemporaryFile() as fd:
        result = parseur.Document.upload_file(mailbox_id=120, file_path=fd.name)

        mock_request.assert_called_once()
        method, url = mock_request.call_args[0]
        files = mock_request.call_args[1]["files"]

        assert method == "POST"
        assert url == "/parser/120/upload"
        # files["file"] is (filename, fileobj)
        assert files["file"][1].name == fd.name

        assert result["message"] == result.message == "OK"
        assert (
            result["attachments"]
            == result.attachments
            == [
                {
                    "DocumentID": "daf8799eedc342ff93f824eaeb327171",
                    "name": "April-3765.pdf",
                }
            ]
        )


@patch("parseur.client.requests.get")
def test_document_logs_returns_logs(mock_request, document_log_data):

    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = document_log_data
    mock_request.return_value = mock_response

    logs = list(parseur.Document.logs(2898))

    mock_request.assert_called_once()
    args, kwargs = mock_request.call_args
    url = args[0]
    assert url == "https://api.parseur.com/document/2898/log_set"

    assert len(logs) == 2

    log1, log2 = logs

    # Log 1 : PARSEDOK
    assert log1.id == log1["id"] == 6319
    assert log1.code == log1["code"] == "PARSEDOK"
    assert log1.status == log1["status"] == "SUCCESS"
    assert log1.message == log1["message"]
    assert log1.message.startswith("Processed with AI")
    assert log1.document == log1["document"] == 2898
    assert log1.initiator == log1["initiator"] == "support@parseur.com"
    assert log1.initiator_name == log1["initiator_name"] == "Parseur"

    # Log 2 : INCOMING
    assert log2.id == log2["id"] == 6316
    assert log2.code == log2["code"] == "INCOMING"
    assert log2.status == log2["status"] == "INFO"
    assert log2.message == log2["message"] == "Received"
    assert log2.initiator == log2["initiator"] == "support@parseur.com"
    assert log2.initiator_name == log2["initiator_name"] == "Parseur"


@patch("parseur.document.time.sleep", lambda *a, **k: None)
@patch("parseur.client.Client.request")
def test_wait_returns_when_final(mock_request, document_data):
    analyzing = {**document_data, "status": "ANALYZING"}
    done = {**document_data, "status": "PARSEDOK"}
    mock_request.side_effect = [analyzing, done]

    calls = []
    doc = parseur.Document.wait("abc123", on_poll=lambda e, s: calls.append(s))

    assert doc["status"] == "PARSEDOK"
    assert mock_request.call_count == 2
    # on_poll is invoked once per status check.
    assert calls == ["ANALYZING", "PARSEDOK"]


def http_error(status_code):
    response = requests.Response()
    response.status_code = status_code
    return requests.HTTPError(f"{status_code} error", response=response)


@patch("parseur.document.time.sleep", lambda *a, **k: None)
@patch("parseur.client.Client.request")
def test_wait_after_an_upload_waits_for_the_document_to_be_created(
    mock_request, document_data
):
    # An upload answers before Parseur creates its documents
    done = {**document_data, "status": "PARSEDOK"}
    mock_request.side_effect = [http_error(404), done]

    calls = []
    doc = parseur.Document.wait(
        "abc123", on_poll=lambda e, s: calls.append(s), just_uploaded=True
    )

    assert doc["status"] == "PARSEDOK"
    # on_poll gets real statuses only
    assert calls == ["PARSEDOK"]


@patch("parseur.document.time.sleep", lambda *a, **k: None)
@patch("parseur.document.NOT_CREATED_WAIT", 0)
@patch("parseur.client.Client.request")
def test_wait_after_an_upload_fails_on_a_document_never_created(mock_request):
    # e.g. a zip: its entries get IDs of their own
    mock_request.side_effect = http_error(404)

    with pytest.raises(requests.HTTPError):
        parseur.Document.wait("abc123", just_uploaded=True)


@patch("parseur.document.time.sleep", lambda *a, **k: None)
@patch("parseur.client.Client.request")
def test_wait_fails_at_once_on_a_document_deleted_while_waiting(
    mock_request, document_data
):
    analyzing = {**document_data, "status": "ANALYZING"}
    mock_request.side_effect = [analyzing, http_error(404)]

    with pytest.raises(requests.HTTPError):
        parseur.Document.wait("abc123", just_uploaded=True)
    assert mock_request.call_count == 2


@patch("parseur.client.Client.request")
def test_wait_on_an_unknown_document_fails_at_once(mock_request):
    mock_request.side_effect = http_error(404)

    with pytest.raises(requests.HTTPError):
        parseur.Document.wait("abc123")
    assert mock_request.call_count == 1


@patch("parseur.client.Client.request")
def test_wait_raises_other_http_errors(mock_request):
    mock_request.side_effect = http_error(403)

    with pytest.raises(requests.HTTPError):
        parseur.Document.wait("abc123", just_uploaded=True)


@patch("parseur.document.time.sleep", lambda *a, **k: None)
@patch("parseur.client.Client.request")
def test_upload_file_and_wait_waits_for_the_document_to_be_created(
    mock_request, document_upload_file_data, document_data
):
    done = {**document_data, "status": "PARSEDOK"}
    mock_request.side_effect = [document_upload_file_data, http_error(404), done]

    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        doc = parseur.Document.upload_file_and_wait(120, f.name)

    assert doc["status"] == "PARSEDOK"


@patch("parseur.document.time.sleep", lambda *a, **k: None)
@patch("parseur.document.MAX_WAIT", 0)
@patch("parseur.client.Client.request")
def test_wait_times_out_while_pending(mock_request, document_data):
    mock_request.return_value = {**document_data, "status": "ANALYZING"}

    with pytest.raises(TimeoutError):
        parseur.Document.wait("abc123")


@patch("parseur.document.time.sleep", lambda *a, **k: None)
@patch("parseur.client.Client.request")
def test_upload_file_and_wait(mock_request, document_upload_file_data, document_data):
    done = {**document_data, "status": "PARSEDOK"}
    # 1st call: the upload; 2nd call: the status poll.
    mock_request.side_effect = [document_upload_file_data, done]

    with tempfile.NamedTemporaryFile() as fd:
        doc = parseur.Document.upload_file_and_wait(120, fd.name)

    assert doc["status"] == "PARSEDOK"
    assert mock_request.call_args_list[0].args[0] == "POST"
    assert mock_request.call_args_list[1].args[0] == "GET"


@patch("parseur.document.time.sleep", lambda *a, **k: None)
@patch("parseur.client.Client.request")
def test_upload_text_and_wait(mock_request, document_upload_text_data, document_data):
    done = {**document_data, "status": "PARSEDOK"}
    mock_request.side_effect = [document_upload_text_data, done]

    doc = parseur.Document.upload_text_and_wait(
        "inbox@robot.parseur.com", "Subject", body_plain="hi"
    )

    assert doc["status"] == "PARSEDOK"
    assert mock_request.call_count == 2


@patch("parseur.client.Client.request")
def test_upload_file_sends_filename(mock_request, document_upload_file_data, tmp_path):
    mock_request.return_value = document_upload_file_data
    f = tmp_path / "invoice.pdf"
    f.write_bytes(b"%PDF-1.4 ...")

    parseur.Document.upload_file(120, str(f))

    args, kwargs = mock_request.call_args
    assert args == ("POST", "/parser/120/upload")
    # the upload carries the file's name.
    assert kwargs["files"]["file"][0] == "invoice.pdf"


def test_upload_file_missing_path_raises():
    with pytest.raises(FileNotFoundError):
        parseur.Document.upload_file(120, "/no/such/file-xyz.pdf")


@patch("parseur.client.requests.get")
def test_document_logs_reads_an_entry_without_mailbox(mock_request, document_log_data):
    # Processing steps queued or started are logged without their mailbox
    entry = {
        **document_log_data["results"][0],
        "code": "ai_process.queued",
        "parser": None,
        "parser_name": None,
    }
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {**document_log_data, "results": [entry]}
    mock_request.return_value = mock_response

    (log,) = parseur.Document.logs(2898)

    assert log["code"] == "ai_process.queued"
    assert log["parser"] is None
    assert log["parser_name"] is None
