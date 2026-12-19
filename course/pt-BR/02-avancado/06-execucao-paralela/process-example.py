from multiprocessing import Event, Pipe, Pool, Process, Queue


def enviar(canal, fila, pronto):
    canal.send("mensagem pelo pipe")
    canal.close()
    fila.put("mensagem pela fila")
    pronto.set()


def dobro(numero):
    return numero * 2


if __name__ == "__main__":
    receptor, emissor = Pipe(duplex=False)
    fila = Queue()
    pronto = Event()
    processo = Process(target=enviar, args=(emissor, fila, pronto))
    processo.start()
    emissor.close()
    with receptor:
        if receptor.poll(5):
            print(receptor.recv())
    if pronto.wait(timeout=5):
        print(fila.get(timeout=5))
    processo.join(timeout=5)
    if processo.is_alive():
        processo.terminate()
        processo.join()
    fila.close()
    fila.join_thread()
    with Pool(2) as grupo:
        print(grupo.map(dobro, range(5)))
