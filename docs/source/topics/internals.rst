How an HTTP route works
=======================

To follow a request through Chalice, start with a route that takes a path
parameter. You can run this example without deploying the application.

.. code-block:: python

    from chalice import Chalice
    from chalice.test import Client

    app = Chalice(app_name='greetings')


    @app.route('/hello/{name}')
    def hello(name):
        return {'message': 'Hello, ' + name}


    with Client(app) as client:
        response = client.http.get('/hello/Ada')
        assert response.json_body == {'message': 'Hello, Ada'}

Registration
------------

When Python imports the application, the decorator registers the view in
``app.routes``. Look up ``app.routes['/hello/{name}']['GET']`` to inspect the
route entry. It holds the view function and the names of the path
parameters. The key is the path template, so each new name in a request
uses the same entry.

Deployment
----------

For ``chalice deploy``, start at ``Deployer._deploy`` in
``chalice/deploy/deployer.py``. The application graph builder turns the
application configuration into resource models. The build stage prepares
artifacts such as the Lambda deployment package. The planner works out
which operations to perform, and the executor runs the plan. If the
route is registered locally but missing from the generated API
definition, follow the REST API resource through the build stage.

Request handling
----------------

For a deployed REST API, API Gateway sends a Lambda event containing the
resource path ``/hello/{name}``, the HTTP method ``GET``, and the path
parameter ``name`` with value ``Ada``. In ``chalice/app.py``,
``Chalice.__call__`` delegates to ``RestAPIEventHandler``. Its middleware
chain wraps ``_main_rest_api_handler``, which looks up the route entry and
passes the path parameters as keyword arguments to the view. Chalice
wraps the returned dictionary in a ``Response`` and serializes the result
for API Gateway.

To inspect this locally, put a breakpoint in ``_main_rest_api_handler``
and run the example. Compare ``event['requestContext']['resourcePath']``
with ``event['pathParameters']``. See :doc:`testing` for more ways to
exercise the application.
