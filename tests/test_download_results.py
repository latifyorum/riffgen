from collections import OrderedDict
from http.server import ThreadingHTTPServer
import json
from threading import Thread
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

from riffgen import gui
from riffgen.models import Candidate


def test_downloads_stay_with_their_results(monkeypatch):
    monkeypatch.setattr(gui, "_download_results", OrderedDict())
    monkeypatch.setattr(gui, "MAX_DOWNLOAD_RESULTS", 2)

    def candidates(ctx, **kwargs):
        strategy = str(ctx.song.tempo)
        return [Candidate(1, strategy, 0, 1, [])], 1

    def write_stub(buf, song, tracks):
        names = ",".join(name for name, _ in tracks)
        buf.write(f"{song.tempo}:{names}".encode())

    monkeypatch.setattr(gui, "generate_candidates", candidates)
    monkeypatch.setattr(gui, "write_midi", write_stub)

    with ThreadingHTTPServer(("127.0.0.1", 0), gui.Handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}"

        def generate(bpm):
            url = f"{base}/api/generate_chords?chords_text=C&bpm={bpm}"
            with urlopen(Request(url, data=b""), timeout=3) as response:
                return json.load(response)["result_id"]

        def download(result, which):
            with urlopen(f"{base}/midi/{result}/{which}.mid", timeout=3) as response:
                return response.read()

        try:
            first = generate(120)
            second = generate(150)
            assert first != second
            assert download(first, "1") == b"500000:01 500000 o0"
            assert download(second, "1") == b"400000:01 400000 o0"
            assert download(first, "all") == b"500000:01 500000 o0"
            generate(100)
            with pytest.raises(HTTPError) as expired:
                download(first, "1")
            assert expired.value.code == 404
            assert download(second, "1") == b"400000:01 400000 o0"
        finally:
            server.shutdown()
            thread.join()
