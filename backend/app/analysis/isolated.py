"""Menjalankan fungsi di proses terpisah dengan batas waktu. Utas tidak bisa dihentikan paksa, sedangkan proses bisa."""
import multiprocessing
import os
from collections.abc import Callable
from multiprocessing.connection import Connection


class TooSlow(Exception):
    pass


def _child(answer: Connection, function: Callable, args: tuple) -> None:
    os.nice(10)
    answer.send(function(*args))


class Processes:
    def __init__(self):
        self.context = multiprocessing.get_context("spawn")
        self.running: set = set()
        self.stopping = False

    def run(self, function: Callable, args: tuple, seconds: float) -> object:
        """Hasil fungsi. TooSlow bila melewati batas, EOFError bila prosesnya mati sebelum menjawab."""
        receive, send = self.context.Pipe(duplex=False)
        process = self.context.Process(target=_child, args=(send, function, args), daemon=True)
        process.start()
        send.close()
        self.running.add(process)
        try:
            if self.stopping:
                process.kill()
            if not receive.poll(seconds):
                raise TooSlow
            return receive.recv()
        finally:
            self.running.discard(process)
            process.kill()
            process.join()
            receive.close()

    def stop(self) -> None:
        self.stopping = True
        for process in list(self.running):
            process.kill()
