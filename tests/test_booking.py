from django.test import SimpleTestCase


class ProjectSetupSmokeTest(SimpleTestCase):
    """Basic smoke check that the skeleton boots and serves the home route."""

    def test_home_page_returns_200(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Cinema Ticket Booking System')
