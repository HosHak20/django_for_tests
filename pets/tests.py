from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Pet

User = get_user_model()


class PetModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="tester", password="pass1234")
        self.pet = Pet.objects.create(
            owner=self.user,
            name="Барсик",
            hour=8,
            sleep=50,
            food=50,
            social=50,
        )

    def test_period_and_time_label(self):
        self.pet.hour = 8
        self.assertEqual(self.pet.time_label, "08:00")

        self.pet.hour = 23
        self.assertEqual(self.pet.period, "ночь")
        self.assertEqual(self.pet.time_label, "23:00")

    def test_advance_hour_moves_time_and_lowers_social(self):
        self.pet.hour = 10
        self.pet.social = 50
        self.pet.advance_hour()

        self.pet.refresh_from_db()
        self.assertEqual(self.pet.hour, 11)
        self.assertLess(self.pet.social, 50)

    def test_advance_hour_at_night_increases_sleep(self):
        self.pet.hour = 22
        self.pet.sleep = 40
        self.pet.advance_hour()

        self.pet.refresh_from_db()
        self.assertEqual(self.pet.hour, 23)
        self.assertGreater(self.pet.sleep, 40)

    def test_feed_at_night_does_not_increase_sleep(self):
        self.pet.hour = 22
        self.pet.sleep = 40
        self.pet.food = 40
        self.pet.feed()

        self.pet.refresh_from_db()
        self.assertEqual(self.pet.hour, 23)
        self.assertLessEqual(self.pet.sleep, 40)
        self.assertGreater(self.pet.food, 40)

    def test_talk_increases_social_and_advances_hour(self):
        self.pet.hour = 14
        self.pet.social = 40
        self.pet.talk()

        self.pet.refresh_from_db()
        self.assertEqual(self.pet.hour, 15)
        self.assertEqual(self.pet.social, 50)


class PetViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="viewer", password="pass1234")
        self.pet = Pet.objects.create(owner=self.user, hour=8, sleep=50, food=50, social=50)

    def test_pet_page_requires_login(self):
        response = self.client.get(reverse("pet_page"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response.url)

    def test_feed_button_updates_pet(self):
        self.client.login(username="viewer", password="pass1234")
        before_food = self.pet.food
        before_hour = self.pet.hour
        response = self.client.post(reverse("feed_pet"))
        self.assertEqual(response.status_code, 302)

        self.pet.refresh_from_db()
        self.assertEqual(self.pet.hour, (before_hour + 1) % 24)
        self.assertNotEqual(self.pet.food, before_food)
