from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

import zmq


@dataclass
class ZmqConfig:
    pub_endpoint: str
    sub_endpoint: str
    topic: str


class ZmqPublisher:
    def __init__(self, endpoint: str, topic: str):
        self._ctx = zmq.Context.instance()
        self._sock = self._ctx.socket(zmq.PUB)
        self._sock.bind(endpoint)
        self._topic = topic

    def publish(self, payload: dict[str, Any]) -> None:
        self._sock.send_string(f"{self._topic} {json.dumps(payload)}")


class ZmqSubscriber:
    def __init__(self, endpoint: str, topic: str):
        self._ctx = zmq.Context.instance()
        self._sock = self._ctx.socket(zmq.SUB)
        self._sock.connect(endpoint)
        self._sock.setsockopt_string(zmq.SUBSCRIBE, topic)
        self._topic = topic

    def recv(self) -> dict[str, Any]:
        raw = self._sock.recv_string()
        _, msg = raw.split(" ", 1)
        return json.loads(msg)
