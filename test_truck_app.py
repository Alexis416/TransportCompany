import unittest
import sqlite3
import truck_app

CREATE_TABLE_SQL = '''CREATE TABLE IF NOT EXISTS trucks
                         (id INTEGER PRIMARY KEY, model TEXT, capacity REAL, length REAL,
                          width REAL, height REAL, is_available BOOLEAN)'''


class TestTransportManager(unittest.TestCase):

    def create_tm_with_memory_db(self):
        tm = truck_app.TransportManager()
        tm.conn = sqlite3.connect(':memory:')
        tm.c = tm.conn.cursor()
        tm.c.execute(CREATE_TABLE_SQL)
        tm.conn.commit()
        return tm

    def test_add_truck(self):
        # Arrange
        tm = self.create_tm_with_memory_db()
        # Act
        tm.add_truck("Volvo", 10.0, 6.0, 2.5, 3.0)
        all_trucks = tm.get_all_trucks()
        # Assert
        self.assertEqual(len(all_trucks), 1, "После добавления в базу данных должен быть один грузовик")
        truck = all_trucks[0]
        self.assertEqual(truck[1], "Volvo")
        self.assertAlmostEqual(truck[2], 10.0)

    def test_book_truck_success(self):
        # Arrange
        tm = self.create_tm_with_memory_db()
        tm.add_truck("MAN", 5.0, 4.0, 2.0, 2.0)
        truck_id = tm.get_all_trucks()[0][0]
        # Act
        booked = tm.book_truck(truck_id, weight=5.0, len_gr=4.0, wid_gr=2.0, hei_gr=2.0)
        # Assert
        self.assertTrue(booked, "Бронирование должно быть выполнено успешно, когда вес и габариты соответствуют вместимости.")
        self.assertEqual(len(tm.get_available_trucks()), 0, "Свободных грузовиков после бронирования нет")
        self.assertEqual(len(tm.get_booked_trucks()), 1, "Один грузовик должен быть в списке забронированных")

    def test_book_truck_failure_case1(self):
        # Arrange
        tm = self.create_tm_with_memory_db()
        tm.add_truck("Iveco", 3.0, 3.0, 1.5, 1.5)
        truck_id = tm.get_all_trucks()[0][0]
        # Act
        res_dim = tm.book_truck(truck_id, weight=2.0, len_gr=4.0, wid_gr=1.0, hei_gr=1.0)
        # Assert
        self.assertFalse(res_dim, "Бронирование не выполняется, если длина превышает длину грузовика")
        self.assertEqual(len(tm.get_available_trucks()), 1, "Грузовик должен оставаться доступным после неудачного бронирования")

    def test_book_truck_failure_case2(self):
        # Arrange
        tm = self.create_tm_with_memory_db()
        tm.add_truck("Iveco", 3.0, 3.0, 1.5, 1.5)
        truck_id = tm.get_all_trucks()[0][0]
        # Act
        res_over = tm.book_truck(truck_id, weight=4.0, len_gr=2.0, wid_gr=1.0, hei_gr=1.0)
        # Assert
        self.assertFalse(res_over, "Бронирование не выполняется, если вес превышает вместимость")
        self.assertEqual(len(tm.get_available_trucks()), 1, "Грузовик должен оставаться доступным после неудачного бронирования")

    def test_remove_truck(self):
        # Arrange
        tm = self.create_tm_with_memory_db()
        tm.add_truck("Scania", 8.0, 6.0, 2.5, 3.0)
        tm.add_truck("DAF", 6.0, 5.0, 2.2, 2.8)
        all_before = tm.get_all_trucks()
        # Act
        first_id = all_before[0][0]
        tm.remove_truck(first_id)
        all_after = tm.get_all_trucks()
        # Assert
        self.assertEqual(len(all_before) - 1, len(all_after))
        remaining_models = [t[1] for t in all_after]
        self.assertIn("DAF", remaining_models)
        self.assertNotIn("Scania", remaining_models)

    def test_cannot_book_already_booked_truck(self):
        # Arrange
        tm = self.create_tm_with_memory_db()
        tm.add_truck("Renault", 4.0, 4.0, 2.0, 2.0)
        truck_id = tm.get_all_trucks()[0][0]
        # Act
        ok = tm.book_truck(truck_id, weight=2.0, len_gr=2.0, wid_gr=1.0, hei_gr=1.0)
        again = tm.book_truck(truck_id, weight=1.0, len_gr=1.0, wid_gr=1.0, hei_gr=1.0)
        # Assert
        self.assertTrue(ok, "Первоначальное бронирование должно быть успешным")
        self.assertFalse(again, "Невозможно забронировать уже забронированный грузовик")
        self.assertEqual(len(tm.get_booked_trucks()), 1)


if __name__ == '__main__':
    unittest.main()
