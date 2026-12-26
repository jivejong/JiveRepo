"""The MQTT publisher wrapper (doc 04) against a fake paho boundary: credentials only when given, a QoS 1 publish is acknowledged
by its PUBACK and by nothing else, a dropped connection forgets what was in flight, the control topic is subscribed on every connect,
and paho's network-thread callbacks never deadlock against publish(). Offline."""
import contextlib
import io
import sys
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))

import _probe_support  # noqa: E402,F401
from probe.publisher import MqttPublisher  # noqa: E402


class FakeReason:
    def __init__(self, failure=False, text="Not authorized"):
        self.is_failure = failure
        self._text = text

    def __str__(self):
        return self._text if self.is_failure else "Success"


class FakeInfo:
    def __init__(self, rc, mid):
        self.rc, self.mid = rc, mid


class FakeClient:
    def __init__(self, version, client_id=None, clean_session=None):
        self.args = SimpleNamespace(version=version, client_id=client_id, clean_session=clean_session)
        self.calls, self.mids, self.publish_rc = [], 0, 0
        self.on_connect = self.on_disconnect = self.on_publish = self.on_message = None

    def username_pw_set(self, username, password):
        self.calls.append(("username_pw_set", username, password))

    def reconnect_delay_set(self, min_delay, max_delay):
        self.calls.append(("reconnect_delay_set", min_delay, max_delay))

    def connect_async(self, host, port, keepalive):
        self.calls.append(("connect_async", host, port, keepalive))

    def loop_start(self):
        self.calls.append(("loop_start",))

    def loop_stop(self):
        self.calls.append(("loop_stop",))

    def disconnect(self):
        self.calls.append(("disconnect",))

    def subscribe(self, topic, qos):
        self.calls.append(("subscribe", topic, qos))

    def publish(self, topic, payload, qos):
        self.calls.append(("publish", topic, payload, qos))
        self.mids += 1
        return FakeInfo(self.publish_rc, self.mids)

    def simulate_connect(self, session_present=False, failure=False, reason="Not authorized"):
        flags = None if failure else SimpleNamespace(session_present=session_present)
        self.on_connect(self, None, flags, FakeReason(failure, reason))

    def simulate_disconnect(self, reason="unexpected"):
        self.on_disconnect(self, None, None, reason)

    def simulate_puback(self, mid):
        self.on_publish(self, None, mid)

    def simulate_message(self, payload):
        self.on_message(self, None, SimpleNamespace(payload=payload))


FAKE_MQTT = SimpleNamespace(Client=FakeClient, CallbackAPIVersion=SimpleNamespace(VERSION2="v2"), MQTT_ERR_SUCCESS=0)


def publisher(mqtt=FAKE_MQTT, **kw):
    kw.setdefault("host", "broker.lan")
    kw.setdefault("port", 1883)
    kw.setdefault("client_id", "probe-01")
    return MqttPublisher(mqtt=mqtt, **kw)


def connect(p):
    p.client.simulate_connect()


class SetupTests(unittest.TestCase):
    def test_a_fresh_session_the_fixed_client_id_and_paho_2(self):
        p = publisher()
        self.assertEqual((p.client.args.version, p.client.args.client_id, p.client.args.clean_session), ("v2", "probe-01", True))

    def test_credentials_are_set_only_when_given(self):
        self.assertNotIn("username_pw_set", [c[0] for c in publisher().client.calls])
        with_creds = publisher(username="probe-01", password="pw")
        self.assertIn(("username_pw_set", "probe-01", "pw"), with_creds.client.calls)

    def test_start_connects_without_blocking_and_reconnects_with_a_backoff(self):
        p = publisher(keepalive=60)
        p.start()
        names = [c[0] for c in p.client.calls]
        self.assertIn(("connect_async", "broker.lan", 1883, 60), p.client.calls)
        self.assertIn("loop_start", names)
        self.assertIn(("reconnect_delay_set", 1, 30), p.client.calls)
        self.assertNotIn("connect", names)


class ConnectionTests(unittest.TestCase):
    def test_it_is_not_connected_until_the_broker_accepts(self):
        p = publisher(control_topic="force/control/probe-01")
        self.assertFalse(p.connected)
        connect(p)
        self.assertTrue(p.connected)
        self.assertIsNone(p.disconnect_reason)

    def test_a_refused_connection_stays_down_and_says_why(self):
        p = publisher()
        p.client.simulate_connect(failure=True, reason="Not authorized")
        self.assertFalse(p.connected)
        self.assertTrue(p.disconnect_reason.startswith("connect_refused"))

    def test_the_control_topic_is_subscribed_at_qos_1_on_every_connect(self):
        p = publisher(control_topic="force/control/probe-01")
        connect(p)
        connect(p)
        self.assertEqual([c for c in p.client.calls if c[0] == "subscribe"], [("subscribe", "force/control/probe-01", 1)] * 2)

    def test_a_control_message_reaches_the_callback(self):
        got = []
        p = publisher(control_topic="t", on_control=got.append)
        p.client.simulate_message(b'{"mode":"STEALTH"}')
        self.assertEqual(got, [b'{"mode":"STEALTH"}'])

    def test_a_disconnect_marks_it_down_with_a_reason_and_forgets_what_was_in_flight(self):
        p = publisher()
        connect(p)
        p.publish("t", b"x", "EV1")
        p.client.simulate_disconnect("unexpected")
        self.assertFalse(p.connected)
        self.assertIn("client_disconnected", p.disconnect_reason)
        p.client.simulate_puback(1)
        self.assertEqual(p.acked(), [])


class PollingReconciliationTests(unittest.TestCase):
    def test_acked_alone_with_no_further_publish_drains_the_queue(self):
        p = publisher()
        connect(p)
        mids = {}
        for key in ("E1", "E2", "E3"):
            self.assertTrue(p.publish("t", b"x", key))
            mids[key] = p.client.mids
        for mid in mids.values():
            p.client.simulate_puback(mid)
        self.assertEqual(sorted(p.acked()), ["E1", "E2", "E3"])
        self.assertEqual(p.acked(), [])


class JournaldLoggingTests(unittest.TestCase):
    def test_a_successful_connect_is_logged_with_the_session_state(self):
        p = publisher(control_topic="force/control/probe-01")
        buf = io.StringIO()
        with contextlib.redirect_stderr(buf):
            p.client.simulate_connect(session_present=True)
        self.assertIn("probe: MQTT connected (session present: True)", buf.getvalue())

    def test_a_refused_connect_is_logged_with_the_reason_and_never_subscribes(self):
        p = publisher(control_topic="force/control/probe-01")
        buf = io.StringIO()
        with contextlib.redirect_stderr(buf):
            p.client.simulate_connect(failure=True)
        self.assertIn("probe: MQTT connect refused:", buf.getvalue())
        self.assertNotIn("subscribe", [c[0] for c in p.client.calls])

    def test_a_disconnect_is_logged_with_the_same_reason_text_the_runtime_sees(self):
        p = publisher()
        connect(p)
        buf = io.StringIO()
        with contextlib.redirect_stderr(buf):
            p.client.simulate_disconnect("keepalive")
        self.assertIn(f"probe: MQTT disconnected: {p.disconnect_reason}", buf.getvalue())

    def test_two_disconnect_callbacks_for_the_same_drop_print_only_one_line(self):
        p = publisher()
        connect(p)
        buf = io.StringIO()
        with contextlib.redirect_stderr(buf):
            p.client.simulate_disconnect("keepalive")
            p.client.simulate_disconnect("keepalive")
        self.assertEqual(buf.getvalue().count("probe: MQTT disconnected:"), 1)

    def test_two_full_connect_disconnect_cycles_print_two_lines(self):
        p = publisher()
        connect(p)
        buf = io.StringIO()
        with contextlib.redirect_stderr(buf):
            p.client.simulate_disconnect("keepalive")
            connect(p)
            p.client.simulate_disconnect("keepalive")
        self.assertEqual(buf.getvalue().count("probe: MQTT disconnected:"), 2)


class PublishTests(unittest.TestCase):
    def setUp(self):
        self.p = publisher()
        connect(self.p)

    def test_qos_1_and_a_key_that_comes_back_with_the_puback(self):
        self.assertTrue(self.p.publish("force/telemetry/probe-01", b"payload", "EV1"))
        self.assertEqual(self.p.client.calls[-1], ("publish", "force/telemetry/probe-01", b"payload", 1))
        self.assertEqual(self.p.acked(), [])
        self.p.client.simulate_puback(1)
        self.assertEqual(self.p.acked(), ["EV1"])
        self.assertEqual(self.p.acked(), [])

    def test_acknowledgements_are_matched_by_message_id_in_any_order(self):
        for key in ("A", "B", "C"):
            self.p.publish("t", b"x", key)
        for mid in (3, 1, 2):
            self.p.client.simulate_puback(mid)
        self.assertEqual(sorted(self.p.acked()), ["A", "B", "C"])

    def test_an_unknown_acknowledgement_is_ignored(self):
        self.p.client.simulate_puback(99)
        self.assertEqual(self.p.acked(), [])

    def test_a_publish_the_client_refuses_is_reported_and_not_tracked(self):
        self.p.client.publish_rc = 4
        self.assertFalse(self.p.publish("t", b"x", "EV1"))
        self.p.client.simulate_puback(1)
        self.assertEqual(self.p.acked(), [])

    def test_nothing_is_sent_while_it_believes_the_link_is_down(self):
        self.p.client.simulate_disconnect("gone")
        before = len(self.p.client.calls)
        self.assertFalse(self.p.publish("t", b"x", "EV1"))
        self.assertEqual(len(self.p.client.calls), before)

    def test_reset_drops_the_connection_and_reconnects_without_blocking(self):
        self.p.publish("t", b"x", "EV1")
        self.p.reset()
        self.assertFalse(self.p.connected)
        self.assertEqual(self.p.disconnect_reason, "publish_unacked")
        self.assertEqual([c[0] for c in self.p.client.calls[-2:]], ["disconnect", "connect_async"])
        self.p.client.simulate_puback(1)
        self.assertEqual(self.p.acked(), [])

    def test_close_stops_the_network_thread(self):
        self.p.close()
        self.assertEqual([c[0] for c in self.p.client.calls[-2:]], ["loop_stop", "disconnect"])


class PubackRaceAndDeadlockTests(unittest.TestCase):
    """paho holds its internal mutex across both client.publish() and on_publish; simulate that boundary."""

    def test_a_puback_handled_while_publish_is_still_running_is_not_lost_or_deadlocked(self):
        finished = threading.Event()

        class MutexClient(FakeClient):
            def __init__(self, version, client_id=None, clean_session=None):
                super().__init__(version, client_id, clean_session)
                self._paho_mutex = threading.Lock()

            def publish(self, topic, payload, qos):
                with self._paho_mutex:
                    info = super().publish(topic, payload, qos)
                    racer = threading.Thread(target=lambda: (self.simulate_puback(info.mid), finished.set()), daemon=True)
                    racer.start()
                    racer.join(2.0)
                    return info

        fake = SimpleNamespace(Client=MutexClient, CallbackAPIVersion=FAKE_MQTT.CallbackAPIVersion, MQTT_ERR_SUCCESS=0)
        p = publisher(mqtt=fake)
        connect(p)
        self.assertTrue(p.publish("t", b"x", "E1"))
        self.assertTrue(finished.wait(2.0), "on_publish blocked during publish(): lock-order inversion")
        self.assertEqual(p.acked(), ["E1"])
        self.assertEqual(p.acked(), [])

    def test_a_puback_queued_before_its_mid_is_registered_is_still_reconciled(self):
        p = publisher()
        connect(p)
        p.client.mids = 0
        p.client.simulate_puback(1)
        self.assertTrue(p.publish("t", b"x", "E1"))
        self.assertEqual(p.acked(), ["E1"])
        self.assertEqual(p.acked(), [])

    def test_concurrent_publish_and_network_callbacks_finish_without_deadlock(self):
        class MutexClient(FakeClient):
            def __init__(self, version, client_id=None, clean_session=None):
                super().__init__(version, client_id, clean_session)
                self._paho_mutex = threading.Lock()

            def publish(self, topic, payload, qos):
                with self._paho_mutex:
                    info = super().publish(topic, payload, qos)
                    self.simulate_puback(info.mid)
                    return info

        fake = SimpleNamespace(Client=MutexClient, CallbackAPIVersion=FAKE_MQTT.CallbackAPIVersion, MQTT_ERR_SUCCESS=0)
        p = publisher(mqtt=fake)
        connect(p)
        done = threading.Event()
        errors = []

        def caller():
            try:
                for i in range(100):
                    p.publish("t", b"x", f"E{i}")
                    _ = p.connected
                    p.acked()
            except Exception as e:
                errors.append(e)

        def network():
            try:
                for i in range(50):
                    if i % 5 == 0:
                        p.client.simulate_disconnect("flap")
                        p.client.simulate_connect()
                    p.client.simulate_puback(i + 1)
            except Exception as e:
                errors.append(e)
            finally:
                done.set()

        t1 = threading.Thread(target=caller, daemon=True)
        t2 = threading.Thread(target=network, daemon=True)
        t1.start()
        t2.start()
        t1.join(5.0)
        t2.join(5.0)
        self.assertFalse(t1.is_alive(), "caller thread deadlocked")
        self.assertFalse(t2.is_alive(), "network thread deadlocked")
        self.assertTrue(done.is_set())
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
