import selectors
import socket
import sys
from concurrent.futures import ThreadPoolExecutor


HOST = "127.0.0.1"
MESSAGE = b"Ola, Python!"


def echo_connection(connection):
    with connection:
        connection.settimeout(5)
        data = connection.recv(1024)
        print("Servidor recebeu:", data.decode(), flush=True)
        connection.sendall(data)


def server(mode):
    kind = socket.SOCK_DGRAM if mode == "udp" else socket.SOCK_STREAM
    with socket.socket(socket.AF_INET, kind) as listener:
        listener.bind((HOST, 0))
        listener.settimeout(5)
        if mode != "udp":
            listener.listen()
        print(listener.getsockname()[1], flush=True)
        if mode == "udp":
            data, address = listener.recvfrom(1024)
            print("Servidor recebeu:", data.decode(), flush=True)
            listener.sendto(data, address)
        elif mode == "multiple":
            with selectors.DefaultSelector() as selector, ThreadPoolExecutor(2) as workers:
                selector.register(listener, selectors.EVENT_READ)
                requests = []
                for _ in range(2):
                    if not selector.select(timeout=5):
                        raise TimeoutError("Nenhum cliente conectado")
                    requests.append(workers.submit(echo_connection, listener.accept()[0]))
                for request in requests:
                    request.result()
        else:
            echo_connection(listener.accept()[0])


def client(mode, port, message):
    address = (HOST, port)
    if mode == "udp":
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as connection:
            connection.settimeout(5)
            connection.sendto(message, address)
            response, _ = connection.recvfrom(1024)
    else:
        with socket.create_connection(address, timeout=5) as connection:
            connection.sendall(message)
            response = connection.recv(1024)
    print("Cliente recebeu:", response.decode())


if __name__ == "__main__":
    if sys.argv[1] == "server":
        server(sys.argv[2])
    else:
        payload = sys.argv[4].encode() if len(sys.argv) > 4 else MESSAGE
        client(sys.argv[2], int(sys.argv[3]), payload)
