from unittest.mock import patch


@patch("consumer.mark_event_processed")
@patch("consumer.is_event_processed", return_value=False)
def test_consumer_event_processing(mock_is_processed, mock_mark_processed):
    from consumer import process_event

    event = {
        "productId": "prod-001",
        "newPrice": 2999.99,
        "correlationId": "unit-test-id"
    }

    process_event(event)

    mock_mark_processed.assert_called_once()
