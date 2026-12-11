from datetime import date, datetime


# ==============================================================================
# ЗАДАНИЕ 1: Умный дом (SmartHome, Device, HomeController, DeviceFactory, Observer)
# ==============================================================================
class HomeController:
    """Singleton — единый реестр всех устройств умного дома."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.devices = []
        return cls._instance

    def register(self, device):
        self.devices.append(device)


class HomeObserver:
    def __init__(self, role):
        self.role = role

    def update(self, device_name, state):
        print(f"  [{self.role}] Уведомление: {device_name} -> {state}")


class Device:
    def __init__(self, name):
        self.name = name
        self._state = "выкл"
        self._observers = []
        HomeController().register(self)

    def attach(self, observer):
        self._observers.append(observer)

    def set_state(self, state):
        self._state = state
        for obs in self._observers:
            obs.update(self.name, self._state)


class Lamp(Device):
    pass


class Thermostat(Device):
    pass


class SecurityLock(Device):
    pass


class Camera(Device):
    pass


class DeviceFactory:
    _registry = {
        "lamp": Lamp,
        "thermostat": Thermostat,
        "lock": SecurityLock,
        "camera": Camera,
    }

    @classmethod
    def create(cls, dev_type, name):
        if dev_type not in cls._registry:
            raise ValueError(f"Неизвестное устройство: {dev_type}")
        return cls._registry[dev_type](name)


class SmartHome:
    def __init__(self, address):
        self.address = address
        self.devices = {}  # Композиция: устройства создаются внутри дома

    def add_device(self, dev_type, name):
        dev = DeviceFactory.create(dev_type, name)
        self.devices[name] = dev
        return dev

    def scene(self, scene_name):
        print(f'Активация сценария "{scene_name}" в доме ({self.address}):')
        if scene_name == "Ухожу из дома":
            for dev in self.devices.values():
                if isinstance(dev, Lamp):
                    dev.set_state("выкл")
                elif isinstance(dev, SecurityLock):
                    dev.set_state("закрыто")
                elif isinstance(dev, Camera):
                    dev.set_state("запись")
                elif isinstance(dev, Thermostat):
                    dev.set_state("эко 18°C")


# ==============================================================================
# ЗАДАНИЕ 2: Библиотека (Library, Book, Reader, LibraryCatalog, BookFactory)
# ==============================================================================
class LibraryCatalog:
    """Singleton — общий каталог библиотеки."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.books = []
        return cls._instance


class LibObserver:
    def __init__(self, title):
        self.title = title

    def update(self, msg):
        print(f"  [{self.title}] {msg}")


class Reader(LibObserver):
    def __init__(self, name):
        super().__init__(f"Читатель {name}")
        self.name = name


class Book:
    def __init__(self, title, genre):
        self.title = title
        self.genre = genre
        self.is_issued = False


class BookFactory:
    @staticmethod
    def create(genre, title):
        return Book(title, genre)


class Library:
    DAILY_FINE = 50  # штраф за 1 день просрочки

    def __init__(self, name):
        self.name = name
        self._books = []  # Композиция: книги создаются внутри библиотеки
        self._readers = []  # Агрегация: читатели создаются снаружи
        self._librarian = LibObserver("Библиотекарь")

    def add_book(self, genre, title):
        book = BookFactory.create(genre, title)
        self._books.append(book)
        LibraryCatalog().books.append(book)
        return book

    def register_reader(self, reader):
        self._readers.append(reader)

    def issue_book(self, book, reader):
        if book.is_issued:
            print(f'Книга "{book.title}" уже выдана.')
            return
        book.is_issued = True
        for obs in (reader, self._librarian):
            obs.update(f'Выдана книга "{book.title}" читателю {reader.name}')

    def return_book(self, book, reader, overdue_days=0):
        book.is_issued = False
        fine = overdue_days * self.DAILY_FINE
        fine_info = (
            f" (штраф за просрочку {overdue_days} дн.: {fine} сом)"
            if fine > 0
            else " (без штрафа)"
        )
        for obs in (reader, self._librarian):
            obs.update(f'Возвращена книга "{book.title}"{fine_info}')


# ==============================================================================
# ЗАДАНИЕ 3: Интернет-магазин (ShoppingCart, CartItem, Product, PaymentFactory)
# ==============================================================================
class NotificationService:
    """Singleton + Observer."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def update(self, event):
        print(f"  [NotificationService] {event}")


class InventoryService:
    """Singleton + Observer."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def update(self, event):
        print(f"  [InventoryService] Обновление остатков: {event}")


class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price


class CartItem:
    def __init__(self, product, quantity):
        self.product = product  # Агрегация Product
        self.quantity = quantity

    def subtotal(self):
        return self.product.price * self.quantity


class PaymentMethod:
    def pay(self, amount):
        raise NotImplementedError


class CardPayment(PaymentMethod):
    def pay(self, amount):
        return f"Оплата картой: {amount:.2f} сом"


class CashPayment(PaymentMethod):
    def pay(self, amount):
        return f"Оплата наличными курьеру: {amount:.2f} сом"


class QRPayment(PaymentMethod):
    def pay(self, amount):
        return f"Оплата по QR-коду: {amount:.2f} сом"


class InstallmentPayment(PaymentMethod):
    def pay(self, amount):
        return f"Оплата в рассрочку (3 мес. по {amount / 3:.2f} сом)"


class PaymentFactory:
    _methods = {
        "card": CardPayment,
        "cash": CashPayment,
        "qr": QRPayment,
        "installment": InstallmentPayment,
    }

    @classmethod
    def create(cls, method_type):
        if method_type not in cls._methods:
            raise ValueError(f"Неизвестный способ оплаты: {method_type}")
        return cls._methods[method_type]()


class ShoppingCart:
    def __init__(self):
        self.items = []  # Композиция CartItem
        self.observers = [NotificationService(), InventoryService()]

    def _notify(self, msg):
        for obs in self.observers:
            obs.update(msg)

    def add_item(self, product, quantity=1):
        self.items.append(CartItem(product, quantity))
        self._notify(f"Добавлен товар {product.name} ({quantity} шт.)")

    def checkout(self, payment_type, discount_percent=0):
        raw_total = sum(item.subtotal() for item in self.items)
        final_total = raw_total * (1 - discount_percent / 100)
        payment = PaymentFactory.create(payment_type)
        self._notify(
            f"Заказ оформлен со скидкой {discount_percent}%. {payment.pay(final_total)}"
        )
        return final_total


# ==============================================================================
# ЗАДАНИЕ 4: Система мониторинга (SensorHub, Sensor, SensorFactory, Dashboard)
# ==============================================================================
class SensorHub:
    """Singleton — центр регистрации датчиков."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.sensors = []
        return cls._instance


class AlertService:
    def __init__(self):
        self.history = []

    def update(self, sensor, value):
        msg = f"ТРЕВОГА! Датчик [{sensor.sensor_type}] '{sensor.location}': {value} > порога {sensor.threshold}"
        self.history.append(msg)
        print(f"  [AlertService] {msg}")


class Sensor:
    def __init__(self, sensor_type, location, threshold):
        self.sensor_type = sensor_type
        self.location = location
        self.threshold = threshold
        self.current_value = 0
        self._observers = []
        SensorHub().sensors.append(self)

    def subscribe(self, observer):
        self._observers.append(observer)

    def measure(self, value):
        self.current_value = value
        if value > self.threshold:
            for obs in self._observers:
                obs.update(self, value)


class SensorFactory:
    THRESHOLDS = {
        "temperature": 30.0,
        "humidity": 80.0,
        "pressure": 780.0,
        "co2": 1000.0,
        "noise": 75.0,
    }

    @classmethod
    def create(cls, sensor_type, location):
        if sensor_type not in cls.THRESHOLDS:
            raise ValueError(f"Неизвестный датчик: {sensor_type}")
        return Sensor(sensor_type, location, cls.THRESHOLDS[sensor_type])


class Dashboard:
    def __init__(self, alert_service):
        self.sensors = []  # Агрегация датчиков
        self.alert_service = alert_service

    def add_sensor(self, sensor):
        self.sensors.append(sensor)
        sensor.subscribe(self)

    def update(self, sensor, value):
        print(
            f"  [Dashboard] Обновление экрана: {sensor.location} ({sensor.sensor_type}) = {value}"
        )

    def status_report(self):
        print("Отчёт Dashboard:")
        for s in self.sensors:
            status = "ПРЕВЫШЕНИЕ" if s.current_value > s.threshold else "НОРМА"
            print(
                f"  - {s.location} [{s.sensor_type}]: {s.current_value} (порог {s.threshold}) -> {status}"
            )

    def alert_history(self):
        print(f"История тревог ({len(self.alert_service.history)}):")
        for h in self.alert_service.history:
            print(f"  * {h}")


# ==============================================================================
# ЗАДАНИЕ 5: Ресторан (Order, OrderItem, Dish, Kitchen, MenuFactory)
# ==============================================================================
class Kitchen:
    """Singleton — кухня ресторана."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.orders = []
        return cls._instance


class StaffObserver:
    def __init__(self, role, name):
        self.role = role
        self.name = name

    def update(self, order_id, status):
        print(f"  [{self.role} {self.name}] Заказ #{order_id} -> {status}")


class Dish:
    def __init__(self, name, category, price, prep_time):
        self.name = name
        self.category = category
        self.price = price
        self.prep_time = prep_time


class MenuFactory:
    @staticmethod
    def create(category, name, price, prep_time):
        return Dish(name, category, price, prep_time)


class OrderItem:
    def __init__(self, dish, quantity):
        self.dish = dish  # Агрегация блюда из меню
        self.quantity = quantity


class Order:
    VALID_STATUSES = ["принят", "готовится", "готов", "выдан", "отменён"]

    def __init__(self, order_id):
        self.order_id = order_id
        self.items = []  # Композиция OrderItem
        self.status = "принят"
        self.observers = []
        Kitchen().orders.append(self)

    def add_observer(self, obs):
        self.observers.append(obs)

    def add_item(self, dish, quantity=1):
        self.items.append(OrderItem(dish, quantity))

    def set_status(self, new_status):
        if new_status not in self.VALID_STATUSES:
            raise ValueError("Недопустимый статус заказа")
        self.status = new_status
        for obs in self.observers:
            obs.update(self.order_id, self.status)

    def total_price(self):
        return sum(i.dish.price * i.quantity for i in self.items)

    def avg_prep_time(self):
        total_qty = sum(i.quantity for i in self.items)
        if total_qty == 0:
            return 0
        return sum(i.dish.prep_time * i.quantity for i in self.items) / total_qty


# ==============================================================================
# ЗАДАНИЕ 6: Образовательная платформа (Course, Lesson, Student, CourseManager)
# ==============================================================================
class CourseManager:
    """Singleton — каталог курсов."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.courses = []
        return cls._instance


class Student:
    def __init__(self, name):
        self.name = name
        self.completed_lessons = {}  # lesson -> score

    def update(self, course_title, lesson_title):
        print(
            f'  [Студент {self.name}] Новый урок на курсе "{course_title}": {lesson_title}'
        )

    def complete_lesson(self, lesson, score):
        self.completed_lessons[lesson] = score


class Lesson:
    def __init__(self, title, lesson_type):
        self.title = title
        self.lesson_type = lesson_type  # видео / текст / тест / задание


class CourseFactory:
    @staticmethod
    def create(direction, title):
        return Course(title, direction)


class Course:
    def __init__(self, title, direction):
        self.title = title
        self.direction = direction
        self.lessons = []  # Композиция Lesson
        self.students = []  # Агрегация Student
        CourseManager().courses.append(self)

    def enroll(self, student):
        self.students.append(student)

    def publish_lesson(self, title, lesson_type):
        lesson = Lesson(title, lesson_type)
        self.lessons.append(lesson)
        for s in self.students:
            s.update(self.title, title)
        return lesson

    def student_progress(self, student):
        passed = [l for l in self.lessons if l in student.completed_lessons]
        avg_score = (
            sum(student.completed_lessons[l] for l in passed) / len(passed)
            if passed
            else 0
        )
        return f"{student.name}: пройдено {len(passed)}/{len(self.lessons)} уроков, средний балл: {avg_score:.1f}"


# ==============================================================================
# ЗАДАНИЕ 7: Гостиница (HotelChain, Room, Booking, Guest, RoomFactory)
# ==============================================================================
class HotelChain:
    """Singleton — реестр сети отелей."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.hotels = []
        return cls._instance


class HotelServiceObserver:
    def __init__(self, service_name):
        self.service_name = service_name

    def update(self, room_num, status):
        print(f"  [{self.service_name}] Номер {room_num} -> статус: {status}")


class Guest:
    def __init__(self, name):
        self.name = name


class Booking:
    def __init__(self, guest, check_in, check_out, cost):
        self.guest = guest  # Агрегация Guest
        self.check_in = check_in
        self.check_out = check_out
        self.cost = cost


class Room:
    VALID_STATUSES = ["свободен", "занят", "убирается", "на ремонте"]

    def __init__(self, number, room_type, price_per_night):
        self.number = number
        self.room_type = room_type
        self.price_per_night = price_per_night
        self.status = "свободен"
        self.bookings = []  # Композиция Booking
        self.observers = []

    def add_observer(self, obs):
        self.observers.append(obs)

    def set_status(self, new_status):
        if new_status not in self.VALID_STATUSES:
            raise ValueError("Неизвестный статус номера")
        self.status = new_status
        for obs in self.observers:
            obs.update(self.number, self.status)

    def book(self, guest, check_in, check_out, nights):
        total = nights * self.price_per_night
        b = Booking(guest, check_in, check_out, total)
        self.bookings.append(b)
        self.set_status("занят")
        return b


class RoomFactory:
    TARIFFS = {
        "стандарт": 3000,
        "полулюкс": 5000,
        "люкс": 8500,
        "апартаменты": 12000,
    }

    @classmethod
    def create(cls, room_type, number):
        if room_type not in cls.TARIFFS:
            raise ValueError("Неизвестный тип номера")
        return Room(number, room_type, cls.TARIFFS[room_type])


class Hotel:
    def __init__(self, name):
        self.name = name
        self.rooms = []
        HotelChain().hotels.append(self)

    def add_room(self, room):
        self.rooms.append(room)

    def daily_report(self):
        occupied = sum(1 for r in self.rooms if r.status == "занят")
        load = (occupied / len(self.rooms) * 100) if self.rooms else 0
        revenue = sum(
            r.price_per_night for r in self.rooms if r.status == "занят"
        )
        print(
            f'Отель "{self.name}": загрузка {occupied}/{len(self.rooms)} ({load:.1f}%), выручка за день: {revenue} сом'
        )


# ==============================================================================
# ЗАДАНИЕ 8: Транспортный парк (FleetManager, Vehicle, MaintenanceRecord, Driver)
# ==============================================================================
class FleetManager:
    """Singleton — реестр всего транспорта и статистика."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.vehicles = []
        return cls._instance

    def fleet_report(self):
        total_cost = sum(
            rec.cost for v in self.vehicles for rec in v.maintenance_records
        )
        total_mileage = sum(v.mileage for v in self.vehicles)
        active = sum(1 for v in self.vehicles if v.status == "на маршруте")
        efficiency = (active / len(self.vehicles) * 100) if self.vehicles else 0
        print(
            f"Отчёт по парку ({len(self.vehicles)} ед.): пробег = {total_mileage} км, "
            f"расходы на ТО = {total_cost} сом, КПД (на маршруте) = {efficiency:.1f}%"
        )


class FleetObserver:
    def __init__(self, department):
        self.department = department

    def update(self, plate, status):
        print(f"  [{self.department}] ТС {plate} изменило статус на: {status}")


class Driver:
    def __init__(self, name, license_cat):
        self.name = name
        self.license_cat = license_cat


class MaintenanceRecord:
    def __init__(self, work_date, work_type, cost):
        self.work_date = work_date
        self.work_type = work_type
        self.cost = cost


class Vehicle:
    VALID_STATUSES = ["на маршруте", "в ремонте", "на стоянке", "списан"]

    def __init__(self, plate, v_type, mileage=0):
        self.plate = plate
        self.v_type = v_type
        self.mileage = mileage
        self.status = "на стоянке"
        self.driver = None  # Агрегация Driver
        self.maintenance_records = []  # Композиция MaintenanceRecord
        self.observers = []
        FleetManager().vehicles.append(self)

    def assign_driver(self, driver):
        self.driver = driver

    def add_observer(self, obs):
        self.observers.append(obs)

    def add_maintenance(self, work_date, work_type, cost):
        self.maintenance_records.append(
            MaintenanceRecord(work_date, work_type, cost)
        )

    def set_status(self, new_status):
        if new_status not in self.VALID_STATUSES:
            raise ValueError("Недопустимый статус транспорта")
        self.status = new_status
        for obs in self.observers:
            obs.update(self.plate, self.status)


class VehicleFactory:
    TYPES = ["автобус", "маршрутка", "грузовик", "легковой"]

    @classmethod
    def create(cls, v_type, plate, mileage=0):
        if v_type not in cls.TYPES:
            raise ValueError("Неизвестный тип транспорта")
        return Vehicle(plate, v_type, mileage)


# ==============================================================================
# ДЕМОНСТРАЦИЯ РАБОТЫ ВСЕХ 8 ЗАДАНИЙ
# ==============================================================================
if __name__ == "__main__":
    print("=== 1. УМНЫЙ ДОМ ===")
    home = SmartHome("ул. Манаса, 45")
    owner = HomeObserver("Владелец")
    sec = HomeObserver("Охрана")
    l1 = home.add_device("lamp", "Свет в зале")
    lock1 = home.add_device("lock", "Входная дверь")
    cam1 = home.add_device("camera", "Камера у ворот")
    for d in (l1, lock1, cam1):
        d.attach(owner)
        d.attach(sec)
    home.scene("Ухожу из дома")
    print("Singleton HomeController:", HomeController() is HomeController())

    print("\n=== 2. БИБЛИОТЕКА ===")
    lib = Library("Центральная библиотека")
    r1 = Reader("Айдар")
    lib.register_reader(r1)
    b1 = lib.add_book("Фантастика", "Дюна")
    lib.issue_book(b1, r1)
    lib.return_book(b1, r1, overdue_days=3)

    print("\n=== 3. ИНТЕРНЕТ-МАГАЗИН ===")
    p1 = Product("Ноутбук", 65000)
    p2 = Product("Мышь", 1500)
    cart = ShoppingCart()
    cart.add_item(p1, 1)
    cart.add_item(p2, 2)
    cart.checkout("qr", discount_percent=10)

    print("\n=== 4. СИСТЕМА МОНИТОРИНГА ===")
    alert_srv = AlertService()
    dash = Dashboard(alert_srv)
    s_temp = SensorFactory.create("temperature", "Серверная")
    s_co2 = SensorFactory.create("co2", "Аудитория 305")
    s_temp.subscribe(alert_srv)
    s_co2.subscribe(alert_srv)
    dash.add_sensor(s_temp)
    dash.add_sensor(s_co2)
    s_temp.measure(34.5)
    s_co2.measure(850)
    dash.status_report()
    dash.alert_history()

    print("\n=== 5. РЕСТОРАН ===")
    chef = StaffObserver("Шеф-повар", "Тимур")
    waiter = StaffObserver("Официант", "Алина")
    d1 = MenuFactory.create("Горячее", "Лагман", 320, 15)
    d2 = MenuFactory.create("Напитки", "Чай с лимоном", 80, 5)
    order = Order(101)
    order.add_observer(chef)
    order.add_observer(waiter)
    order.add_item(d1, 2)
    order.add_item(d2, 2)
    order.set_status("готовится")
    order.set_status("готов")
    print(
        f"Сумма заказа: {order.total_price()} сом, среднее время: {order.avg_prep_time()} мин"
    )

    print("\n=== 6. ОБРАЗОВАТЕЛЬНАЯ ПЛАТФОРМА ===")
    st = Student("Руслан")
    course = CourseFactory.create("Программирование", "Python ООП")
    course.enroll(st)
    les1 = course.publish_lesson("Композиция и агрегация", "видео")
    les2 = course.publish_lesson("Паттерны проектирования", "тест")
    st.complete_lesson(les1, 95)
    print(course.student_progress(st))

    print("\n=== 7. ГОСТИНИЦА ===")
    hotel = Hotel("Ала-Тоо Плаза")
    rec_obs = HotelServiceObserver("Ресепшн")
    hk_obs = HotelServiceObserver("Клининг")
    room1 = RoomFactory.create("люкс", 401)
    room2 = RoomFactory.create("стандарт", 102)
    room1.add_observer(rec_obs)
    room1.add_observer(hk_obs)
    hotel.add_room(room1)
    hotel.add_room(room2)
    room1.book(Guest("Бекзод"), "2026-12-12", "2026-12-15", 3)
    hotel.daily_report()

    print("\n=== 8. ТРАНСПОРТНЫЙ ПАРК ===")
    disp = FleetObserver("Диспетчер")
    serv = FleetObserver("Автосервис")
    drv = Driver("Марат", "D")
    bus = VehicleFactory.create("автобус", "01KG 555 AAA", mileage=42000)
    bus.assign_driver(drv)
    bus.add_observer(disp)
    bus.add_observer(serv)
    bus.add_maintenance("2026-12-01", "Замена масла и фильтров", 4500)
    bus.set_status("на маршруте")
    FleetManager().fleet_report()