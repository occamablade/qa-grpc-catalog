from concurrent import futures

import grpc
import pytest
import catalog_pb2_grpc
from server import CatalogService


@pytest.fixture
def stub():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=4))
    catalog_pb2_grpc.add_CatalogServiceServicer_to_server(
        CatalogService(), server
    )
    port = server.add_insecure_port("127.0.0.1:0")
    server.start()

    try:
        with grpc.insecure_channel(f"127.0.0.1:{port}") as channel:
            grpc.channel_ready_future(channel).result(timeout=3)
            yield catalog_pb2_grpc.CatalogServiceStub(channel)
    finally:
        server.stop(0).wait()
