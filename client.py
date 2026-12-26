import grpc

import catalog_pb2
import catalog_pb2_grpc


with grpc.insecure_channel("127.0.0.1:50051") as channel:
    stub = catalog_pb2_grpc.CatalogServiceStub(channel)
    request = catalog_pb2.GetProductRequest(id="missing")
    
    try:
        response = stub.GetProduct(request, timeout=3)
        print(response)
    except grpc.RpcError as error:
        print(error.code())
        print(error.details())

