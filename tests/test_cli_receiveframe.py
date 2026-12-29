'''
Regression tests for the CLI receive loop handling multiple response frames.
'''

import socket

import pytest

import rctclient.cli as cli
from rctclient.exceptions import FrameLengthExceeded, InvalidCommand
from rctclient.frame import make_frame
from rctclient.types import Command


@pytest.fixture
def socket_pair():
    '''Create a local socket pair without using an external TCP connection.'''
    receiver, sender = socket.socketpair()
    try:
        yield receiver, sender
    finally:
        receiver.close()
        sender.close()


def response(object_id: int, payload: bytes = b'\x01') -> bytes:
    '''Create a valid response frame.'''
    return make_frame(Command.RESPONSE, object_id, payload)


def test_multiple_frames_in_one_packet_returns_requested_response(socket_pair):
    receiver, sender = socket_pair
    expected_id = 0x12345678
    sender.sendall(response(0x11111111) + response(0x22222222) + response(expected_id))

    frame = cli.receive_frame(receiver, target_id=expected_id)

    assert frame.id == expected_id
    assert frame.data == b'\x01'


def test_last_valid_response_for_requested_id_wins(socket_pair):
    receiver, sender = socket_pair
    expected_id = 0x12345678
    sender.sendall(response(expected_id, b'\x01') + response(expected_id, b'\x02'))

    frame = cli.receive_frame(receiver, target_id=expected_id)

    assert frame.id == expected_id
    assert frame.data == b'\x02'


def test_unfiltered_call_keeps_first_frame_behavior(socket_pair):
    receiver, sender = socket_pair
    first_id = 0x12345678
    sender.sendall(response(first_id) + response(0x87654321))

    frame = cli.receive_frame(receiver)

    assert frame.id == first_id


def test_frame_split_across_socket_reads(socket_pair, monkeypatch):
    receiver, sender = socket_pair
    data = response(0x12345678)
    split = 4
    sender.sendall(data[:split])
    real_select = cli.select.select
    calls = 0

    def split_select(readers, writers, exceptional, timeout):
        nonlocal calls
        calls += 1
        if calls == 2:
            sender.sendall(data[split:])
        return real_select(readers, writers, exceptional, timeout)

    monkeypatch.setattr(cli.select, 'select', split_select)

    frame = cli.receive_frame(receiver, target_id=0x12345678)

    assert frame.id == 0x12345678


def test_incomplete_trailing_frame_is_preserved_between_calls(socket_pair):
    receiver, sender = socket_pair
    first_id = 0x12345678
    second_id = 0x87654321
    second = response(second_id)
    split = 5
    sender.sendall(response(first_id) + second[:split])

    first_frame = cli.receive_frame(receiver, target_id=first_id)
    assert first_frame.id == first_id

    sender.sendall(second[split:])
    second_frame = cli.receive_frame(receiver, target_id=second_id)
    assert second_frame.id == second_id


def test_crc_invalid_frame_is_skipped_before_valid_response(socket_pair):
    receiver, sender = socket_pair
    expected_id = 0x12345678
    invalid = bytearray(response(expected_id))
    invalid[7] ^= 0x01
    sender.sendall(bytes(invalid) + response(expected_id, b'\x02'))

    frame = cli.receive_frame(receiver, target_id=expected_id)

    assert frame.id == expected_id
    assert frame.data == b'\x02'


def test_invalid_command_after_valid_response_returns_valid_response(socket_pair):
    receiver, sender = socket_pair
    expected_id = 0x12345678
    sender.sendall(response(expected_id) + b'+\x7f')

    frame = cli.receive_frame(receiver, target_id=expected_id)

    assert frame.id == expected_id


def test_invalid_command_before_valid_response_aborts(socket_pair):
    receiver, sender = socket_pair
    sender.sendall(b'+\x7f' + response(0x12345678))

    with pytest.raises(InvalidCommand):
        cli.receive_frame(receiver, target_id=0x12345678)


def test_unsafe_frame_length_after_valid_response_returns_valid_response(socket_pair):
    receiver, sender = socket_pair
    expected_id = 0x12345678
    malformed = b'+\x05\x00\x00\x00\x00\x01x'
    sender.sendall(response(expected_id) + malformed)

    frame = cli.receive_frame(receiver, target_id=expected_id)

    assert frame.id == expected_id


def test_unsafe_frame_length_without_match_aborts(socket_pair):
    receiver, sender = socket_pair
    sender.sendall(b'+\x05\x00\x00\x00\x00\x01x')

    with pytest.raises(FrameLengthExceeded):
        cli.receive_frame(receiver, target_id=0x12345678)


def test_no_matching_response_does_not_return_foreign_frame(socket_pair, monkeypatch):
    receiver, sender = socket_pair
    sender.sendall(response(0x11111111))
    real_select = cli.select.select
    calls = 0

    def select_until_timeout(readers, writers, exceptional, timeout):
        nonlocal calls
        calls += 1
        if calls == 1:
            return real_select(readers, writers, exceptional, timeout)
        if calls == 2:
            return [], [], []
        raise TimeoutError

    monkeypatch.setattr(cli.select, 'select', select_until_timeout)

    with pytest.raises(TimeoutError):
        cli.receive_frame(receiver, target_id=0x12345678)


def test_receive_buffers_are_separate_for_different_sockets(monkeypatch):
    receiver_one, sender_one = socket.socketpair()
    receiver_two, sender_two = socket.socketpair()
    try:
        first_id = 0x12345678
        second_id = 0x87654321
        first = response(first_id)
        split = 5
        sender_one.sendall(first[:split])
        real_select = cli.select.select

        def select_or_timeout(readers, writers, exceptional, timeout):
            ready = real_select(readers, writers, exceptional, timeout)
            if not ready[0]:
                raise TimeoutError
            return ready

        monkeypatch.setattr(cli.select, 'select', select_or_timeout)
        with pytest.raises(TimeoutError):
            cli.receive_frame(receiver_one, target_id=first_id)

        sender_two.sendall(response(second_id))
        second_frame = cli.receive_frame(receiver_two, target_id=second_id)
        assert second_frame.id == second_id

        sender_one.sendall(first[split:])
        first_frame = cli.receive_frame(receiver_one, target_id=first_id)
        assert first_frame.id == first_id
    finally:
        receiver_one.close()
        sender_one.close()
        receiver_two.close()
        sender_two.close()
