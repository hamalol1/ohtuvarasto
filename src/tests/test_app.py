import unittest

from app import create_app


class TestWarehouseWeb(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_create_and_list_warehouses(self):
        self.client.post(
            "/warehouses",
            data={"name": "Työkalut", "capacity": "20"},
        )
        response = self.client.post(
            "/warehouses",
            data={"name": "Tarvikkeet", "capacity": "50"},
            follow_redirects=True,
        )

        assert b"Ty\xc3\xb6kalut" in response.data
        assert b"Tarvikkeet" in response.data
        assert b"0.0" in response.data
        assert b"20.0" in response.data
        assert b"50.0" in response.data
        assert b"Vapaa tila" in response.data

    def test_add_and_take_stock(self):
        self.client.post(
            "/warehouses",
            data={"name": "Työkalut", "capacity": "10"},
        )
        self.client.post("/warehouses/0/add", data={"amount": "7"})
        response = self.client.post(
            "/warehouses/0/take",
            data={"amount": "2"},
            follow_redirects=True,
        )

        assert b"5.0" in response.data
        assert b"10.0" in response.data
        assert b"Vapaa tila" in response.data
        assert response.data.count(b"<td>5.0</td>") == 2

    def test_invalid_and_negative_capacity_show_error(self):
        for capacity in ("-10", "invalid"):
            with self.subTest(capacity=capacity):
                response = self.client.post(
                    "/warehouses",
                    data={"name": "Työkalut", "capacity": capacity},
                    follow_redirects=True,
                )

                self.assertIn(
                    b"Tilavuuden tulee olla positiivinen luku.",
                    response.data,
                )
                self.assertNotIn(b"Ty\xc3\xb6kalut", response.data)

    def test_invalid_quantity_does_not_change_stock(self):
        self.client.post(
            "/warehouses",
            data={"name": "Työkalut", "capacity": "10"},
        )
        response = self.client.post(
            "/warehouses/0/add",
            data={"amount": "nan"},
            follow_redirects=True,
        )

        assert b"0.0" in response.data
        self.assertIn(
            b"M\xc3\xa4\xc3\xa4r\xc3\xa4n tulee olla positiivinen luku.",
            response.data,
        )

    def test_negative_quantity_shows_error_without_changing_stock(self):
        self.client.post(
            "/warehouses",
            data={"name": "Työkalut", "capacity": "10"},
        )
        response = self.client.post(
            "/warehouses/0/take",
            data={"amount": "-2"},
            follow_redirects=True,
        )

        assert b"0.0" in response.data
        self.assertIn(
            b"M\xc3\xa4\xc3\xa4r\xc3\xa4n tulee olla positiivinen luku.",
            response.data,
        )
