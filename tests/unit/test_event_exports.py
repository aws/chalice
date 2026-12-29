import pytest

import chalice
from chalice import app


@pytest.mark.parametrize('event_type', [
    app.BaseLambdaEvent,
    app.CloudWatchEvent,
    app.DynamoDBEvent,
    app.KinesisEvent,
    app.LambdaFunctionEvent,
    app.S3Event,
    app.SNSEvent,
    app.SQSEvent,
    app.WebsocketEvent,
])
def test_event_type_is_available_from_package(event_type):
    assert getattr(chalice, event_type.__name__) is event_type
