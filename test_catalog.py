import time

import grpc
import pytest

import catalog_pb2
import server
from server import CatalogService


@pytest.mark.parametrize("data_product", [
    ["p1", "Combination Pliers"],
    ["p2", "Hammer"]]
                         )
def test_get_product(stub, data_product):
    product_id, name = data_product
    request = catalog_pb2.GetProductRequest(id=product_id)
    response = stub.GetProduct(request, timeout=3)
    assert response.id == product_id
    assert response.name == name


def test_get_missing_product(stub):
    request = catalog_pb2.GetProductRequest(id="missing")

    with pytest.raises(grpc.RpcError) as exc:
        stub.GetProduct(request, timeout=3)

    assert exc.value.code() == grpc.StatusCode.NOT_FOUND
    assert exc.value.details() == "Product not found"


@pytest.mark.parametrize('id', ['', ' '])
def test_get_product_rejects_empty_id(stub, id):
    request = catalog_pb2.GetProductRequest(id=id)
    with pytest.raises(grpc.RpcError) as exc:
        stub.GetProduct(request, timeout=3)

    assert exc.value.code() == grpc.StatusCode.INVALID_ARGUMENT
    assert exc.value.details() == "Product ID is required"


def test_get_product_deadline_exceeded(monkeypatch, request):
    original_method = CatalogService.GetProduct

    def slow_get_product(self, product_request, context):
        time.sleep(0.5)
        return original_method(self, product_request, context)

    monkeypatch.setattr(CatalogService, "GetProduct", slow_get_product)

    stub = request.getfixturevalue("stub")
    product_request = catalog_pb2.GetProductRequest(id="p1")

    with pytest.raises(grpc.RpcError) as exc:
        stub.GetProduct(product_request, timeout=0.1)

    assert exc.value.code() == grpc.StatusCode.DEADLINE_EXCEEDED


def test_list_products_returns_all_products(stub):
    request = catalog_pb2.ListProductsRequest()
    stream = stub.ListProducts(request, timeout=3)
    products = list(stream)
    expected = {"p1": "Combination Pliers",
                "p2": "Hammer",}
    actual = {}
    for product in products:
        actual[product.id] = product.name
    assert len(products) == len(expected), products
    assert actual == expected, actual


def test_list_products_returns_empty_stream(stub, monkeypatch):
    monkeypatch.setattr(server, "PRODUCTS", {})
    request = catalog_pb2.ListProductsRequest()
    stream = stub.ListProducts(request, timeout=3)
    products = list(stream)
    assert products == [], products
    assert stream.code() == grpc.StatusCode.OK


def test_list_products_handles_interrupted_stream(monkeypatch, request):
    
    def interrupted_stream(self, product_request, context):
        yield catalog_pb2.Product(id="p1", name="Combination Pliers")
        context.abort(grpc.StatusCode.INTERNAL, "Catalog stream interrupted")
    
    monkeypatch.setattr(CatalogService, "ListProducts", interrupted_stream)
    stub = request.getfixturevalue("stub")
    request = catalog_pb2.ListProductsRequest()
    stream = stub.ListProducts(request, timeout=3)
    first_product = next(stream)
    assert first_product.id == "p1"
    assert first_product.name == "Combination Pliers"
    
    with pytest.raises(grpc.RpcError) as exc:
        next(stream)
    
    assert exc.value.code() == grpc.StatusCode.INTERNAL
    assert exc.value.details() == "Catalog stream interrupted"
    