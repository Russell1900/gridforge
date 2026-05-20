class TestEventBus:
    def test_subscribe_and_post(self):
        from engine.event_bus import EventBus

        bus = EventBus()
        received = []

        def handler(**kwargs):
            received.append(kwargs)

        bus.subscribe("TEST_EVENT", handler)
        bus.post("TEST_EVENT", foo=42, bar="hello")

        assert len(received) == 1
        assert received[0] == {"foo": 42, "bar": "hello"}

    def test_multiple_subscribers_receive_in_order(self):
        from engine.event_bus import EventBus

        bus = EventBus()
        order = []

        def handler_a(**kwargs):
            order.append("A")

        def handler_b(**kwargs):
            order.append("B")

        bus.subscribe("TEST_EVENT", handler_a)
        bus.subscribe("TEST_EVENT", handler_b)
        bus.post("TEST_EVENT")

        assert order == ["A", "B"]

    def test_unsubscribed_event_posts_silently(self):
        from engine.event_bus import EventBus

        bus = EventBus()
        # Should not raise
        bus.post("NO_SUBSCRIBERS")

    def test_unsubscribe_removes_handler(self):
        from engine.event_bus import EventBus

        bus = EventBus()
        received = []

        def handler(**kwargs):
            received.append(True)

        bus.subscribe("TEST_EVENT", handler)
        bus.unsubscribe("TEST_EVENT", handler)
        bus.post("TEST_EVENT")

        assert len(received) == 0

    def test_duplicate_subscribe_triggers_once(self):
        from engine.event_bus import EventBus

        bus = EventBus()
        count = []

        def handler(**kwargs):
            count.append(1)

        bus.subscribe("TEST_EVENT", handler)
        bus.subscribe("TEST_EVENT", handler)
        bus.post("TEST_EVENT")

        assert len(count) == 1

    def test_multiple_event_types_independent(self):
        from engine.event_bus import EventBus

        bus = EventBus()
        received_a = []
        received_b = []

        def handler_a(**kwargs):
            received_a.append(True)

        def handler_b(**kwargs):
            received_b.append(True)

        bus.subscribe("EVENT_A", handler_a)
        bus.subscribe("EVENT_B", handler_b)
        bus.post("EVENT_A")

        assert len(received_a) == 1
        assert len(received_b) == 0
