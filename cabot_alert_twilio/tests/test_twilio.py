from unittest.mock import patch

from django.urls import reverse

from cabot.cabotapp.alert import update_alert_plugins
from cabot.cabotapp.models import Service
from cabot.cabotapp.tests.tests_basic import LocalTestCase
from cabot_alert_twilio import models

TWILIO_ENV = {
    'TWILIO_ACCOUNT_SID': 'ACtest',
    'TWILIO_AUTH_TOKEN': 'test-token',
    'TWILIO_OUTGOING_NUMBER': '+15005550006',
}


@patch.dict('os.environ', TWILIO_ENV)
@patch('cabot_alert_twilio.models.rest.Client')
class TestTwilioAlerts(LocalTestCase):
    def setUp(self):
        super(TestTwilioAlerts, self).setUp()
        update_alert_plugins()
        self.sms_alert = models.TwilioSMS.objects.get(title=models.TwilioSMS.name)
        self.phone_call_alert = models.TwilioPhoneCall.objects.get(title=models.TwilioPhoneCall.name)
        models.TwilioUserData.objects.create(
            user=self.user.profile,
            title=models.TwilioUserData.name,
            phone_number='+447700900123',
        )

    def test_sms(self, fake_client):
        self.service.overall_status = Service.ERROR_STATUS
        self.sms_alert.send_alert(self.service, [self.user], [])
        fake_client.assert_called_once_with('ACtest', 'test-token')
        fake_client.return_value.messages.create.assert_called_once_with(
            to='+447700900123',
            from_='+15005550006',
            body='Service Service reporting ERROR status: http://localhost/service/%s/' % self.service.id,
        )

    def test_no_sms_without_phone_numbers(self, fake_client):
        models.TwilioUserData.objects.update(phone_number='')
        self.sms_alert.send_alert(self.service, [self.user], [])
        fake_client.assert_not_called()

    def test_phone_call_for_critical_status(self, fake_client):
        self.service.overall_status = Service.CRITICAL_STATUS
        self.phone_call_alert.send_alert(self.service, [], [self.user])
        fake_client.return_value.calls.create.assert_called_once_with(
            to='+447700900123',
            from_='+15005550006',
            url='http://localhost%s' % reverse('twiml-callback', kwargs={'service_id': self.service.id}),
            method='GET',
        )

    def test_no_phone_call_below_critical_status(self, fake_client):
        self.service.overall_status = Service.ERROR_STATUS
        self.phone_call_alert.send_alert(self.service, [], [self.user])
        fake_client.assert_not_called()

    def test_twiml_callback(self, fake_client):
        url = reverse('twiml-callback', kwargs={'service_id': self.service.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/xml')
        self.assertEqual(
            response.content.decode(),
            '<?xml version="1.0" encoding="UTF-8"?><Response>'
            '<Say voice="woman">This is an urgent message from Arachnys monitoring. '
            'Service "Service" is erroring. Please check Cabot urgently.</Say>'
            '<Hangup /></Response>'
        )
