import pytest
from unittest.mock import MagicMock, patch


def test_classify_returns_normalized_result():
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text='{"category": "billing", "priority": "high", "sentiment": "frustrated", "summary": "Double charge issue.", "confidence": 0.95}')]

    with patch("app.services.classifier.anthropic.Anthropic") as MockClient:
        MockClient.return_value.messages.create.return_value = mock_response
        from app.services.classifier import AIClassifier
        classifier = AIClassifier()
        result = classifier.classify("Charged twice", "I was charged twice for my order.")

    assert result["category"] == "billing"
    assert result["priority"] == "high"
    assert result["sentiment"] == "frustrated"
    assert result["confidence"] == 0.95


def test_classify_coerces_unknown_category():
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text='{"category": "unknown_cat", "priority": "high", "sentiment": "neutral", "summary": "Test", "confidence": 0.5}')]

    with patch("app.services.classifier.anthropic.Anthropic") as MockClient:
        MockClient.return_value.messages.create.return_value = mock_response
        from app.services.classifier import AIClassifier
        classifier = AIClassifier()
        result = classifier.classify("Test", "Test body")

    assert result["category"] == "general"
