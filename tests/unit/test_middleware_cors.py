import pytest

from chalice.app import CORSConfig, Chalice, Response, UnauthorizedError
from chalice.test import Client


@pytest.mark.parametrize('behavior', ['short-circuit', 'error', 'replace'])
def test_middleware_response_includes_app_cors_headers(behavior):
    demo = Chalice('app-name')
    demo.api.cors = True

    @demo.middleware('http')
    def middleware(event, get_response):
        if behavior == 'short-circuit':
            return Response({'test': 123})
        if behavior == 'error':
            raise RuntimeError('middleware failed')
        get_response(event)
        return Response({'replaced': True})

    @demo.route('/test')
    def index():
        return {'hello': 'world'}

    with Client(demo) as c:
        response = c.http.get('/test')
    assert response.status_code == (500 if behavior == 'error' else 200)
    assert response.headers['Access-Control-Allow-Origin'] == '*'
    assert 'Access-Control-Allow-Headers' in response.headers


def test_middleware_error_response_includes_custom_cors():
    demo = Chalice('app-name')
    demo.api.cors = CORSConfig(allow_origin='https://example.com')

    @demo.middleware('http')
    def middleware(event, get_response):
        try:
            raise UnauthorizedError()
        except UnauthorizedError:
            return Response({'error': 'unauthorized'}, status_code=401)

    @demo.route('/test')
    def index():
        return {}

    with Client(demo) as c:
        response = c.http.get('/test')
    assert response.status_code == 401
    assert response.headers['Access-Control-Allow-Origin'] == \
        'https://example.com'


@pytest.mark.parametrize('app_cors,route_options,expected', [
    (False, {}, None),
    (True, {'cors': False}, None),
    (True, {'cors': CORSConfig(allow_origin='https://route.example.com')},
     'https://route.example.com'),
    (False, {'cors': True}, '*'),
])
def test_middleware_respects_route_cors(app_cors, route_options, expected):
    demo = Chalice('app-name')
    demo.api.cors = app_cors

    @demo.middleware('http')
    def middleware(event, get_response):
        return Response({})

    @demo.route('/test', **route_options)
    def index():
        return {}

    with Client(demo) as c:
        response = c.http.get('/test')
    assert response.headers.get('Access-Control-Allow-Origin') == expected


def test_middleware_can_override_cors_header():
    demo = Chalice('app-name')
    demo.api.cors = True

    @demo.middleware('http')
    def middleware(event, get_response):
        return Response(
            {}, headers={
                'access-control-allow-origin': 'https://custom.example.com'
            })

    @demo.route('/test')
    def index():
        return {}

    with Client(demo) as c:
        response = c.http.get('/test')
    origin_headers = {
        name: value for name, value in response.headers.items()
        if name.lower() == 'access-control-allow-origin'
    }
    assert list(origin_headers.values()) == ['https://custom.example.com']


def test_middleware_can_remove_cors_from_original_response():
    demo = Chalice('app-name')
    demo.api.cors = True

    @demo.middleware('http')
    def middleware(event, get_response):
        response = get_response(event)
        response.headers.pop('Access-Control-Allow-Origin')
        return response

    @demo.route('/test')
    def index():
        return {}

    with Client(demo) as c:
        response = c.http.get('/test')
    assert 'Access-Control-Allow-Origin' not in response.headers
