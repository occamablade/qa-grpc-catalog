from concurrent import futures

import grpc

import catalog_pb2
import catalog_pb2_grpc


PRODUCTS = {
    "p1": "Combination Pliers",
    "p2": "Hammer",
}


class CatalogService(catalog_pb2_grpc.CatalogServiceServicer):
    def GetProduct(self, request, context):
        product_id = request.id
        if not product_id.strip():
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "Product ID is required")
        if product_id not in PRODUCTS:
            context.abort(grpc.StatusCode.NOT_FOUND, "Product not found")
        return catalog_pb2.Product(id=product_id, name=PRODUCTS[product_id])

    def ListProducts(self, request, context):
        for product_id, name in PRODUCTS.items():
            yield catalog_pb2.Product(id=product_id, name=name)


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=4))
    catalog_pb2_grpc.add_CatalogServiceServicer_to_server(
        CatalogService(), server
    )
    server.add_insecure_port("127.0.0.1:50051")
    server.start()
    print("gRPC server started on port 50051")
    server.wait_for_termination()


if __name__ == "__main__":
    serve()