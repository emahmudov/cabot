import json

from cabot.cabotapp.tests.tests_basic import LocalTestCase
from django.urls import reverse
from unittest.mock import Mock, patch

from cabot.cabotapp.models import Service
from cabot_alert_slack import models
from cabot.cabotapp.alert import update_alert_plugins

class TestSlackAlerts(LocalTestCase):
    def setUp(self):
        super(TestSlackAlerts, self).setUp()

        # Cabot creates the profile together with the user.
        self.user_profile = self.user.profile
        self.slack_user_data = models.SlackAlertUserData.objects.create(
            slack_alias = "test_user_slack_alias",
            user = self.user_profile,
            title=models.SlackAlertUserData.name,
            )
        self.slack_user_data.save()

        self.service.users_to_notify.add(self.user)

        update_alert_plugins()
        self.slack_plugin = models.SlackAlert.objects.get(title=models.SlackAlert.name)
        self.service.alerts.add(self.slack_plugin)
        self.service.save()
        self.service.update_status()

    def test_users_to_notify(self):
        self.assertEqual(self.service.users_to_notify.all().count(), 1)
        self.assertEqual(self.service.users_to_notify.get(pk=1).username, self.user.username)

    @patch('cabot_alert_slack.models.SlackAlert._send_slack_alert')
    def test_normal_alert(self, fake_slack_alert):
        self.service.overall_status = Service.PASSING_STATUS
        self.service.old_overall_status = Service.ERROR_STATUS
        self.service.save()
        self.service.alert()
        (message, service), kwargs = fake_slack_alert.call_args
        self.assertEqual(service, self.service)
        self.assertEqual(kwargs, {'color': 'good', 'sender': 'Cabot'})
        self.assertIn(u'Service Service *is back to normal*: http://localhost/service/%s/' % self.service.id, message)
        self.assertIn(u'@test_user_slack_alias', message)

    @patch('cabot_alert_slack.models.SlackAlert._send_slack_alert')
    def test_failure_alert(self, fake_slack_alert):
        # Most recent failed
        self.service.overall_status = Service.CALCULATED_FAILING_STATUS
        self.service.old_overall_status = Service.PASSING_STATUS
        self.service.save()
        self.service.alert()
        (message, service), kwargs = fake_slack_alert.call_args
        self.assertEqual(service, self.service)
        self.assertEqual(kwargs, {'color': 'danger', 'sender': 'Cabot'})
        self.assertIn(u'Service Service reporting *failing* status: http://localhost/service/%s/' % self.service.id, message)
        self.assertIn(u'@test_user_slack_alias', message)
        self.assertIn(u'Checks failing:', message)

    @patch.dict('os.environ', {'SLACK_ALERT_CHANNEL': 'alerts', 'SLACK_WEBHOOK_URL': 'https://slack.example.com/webhook'})
    @patch('cabot_alert_slack.models.requests.post')
    def test_webhook_request(self, fake_post):
        self.service.overall_status = Service.CRITICAL_STATUS
        self.service.old_overall_status = Service.PASSING_STATUS
        self.slack_plugin._send_slack_alert('message text', self.service, color='danger', sender='Cabot')
        (url,), kwargs = fake_post.call_args
        payload = json.loads(kwargs['data'])
        self.assertEqual(url, 'https://slack.example.com/webhook')
        self.assertEqual(payload['channel'], '#alerts')
        self.assertEqual(payload['username'], 'Cabot')
        self.assertEqual(payload['attachments'][0]['title'], 'Service')
        self.assertEqual(payload['attachments'][0]['text'], 'message text')
        self.assertEqual(payload['attachments'][0]['color'], 'danger')
        self.assertEqual(payload['attachments'][0]['callback_id'], 'acknowledge_%s' % self.service.id)

    def test_acknowledge_callback(self):
        payload = {
            'callback_id': 'acknowledge_%s' % self.service.id,
            'user': {'name': 'test_user_slack_alias'},
            'attachment_id': '1',
            'original_message': {'attachments': [{'id': 1, 'actions': [{'name': 'acknowledge'}]}]},
        }
        response = self.client.post(reverse('slack-message-callback'), {'payload': json.dumps(payload)})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.service.unexpired_acknowledgement().user, self.user)
        self.assertEqual(response.json()['attachments'], [
            {'id': 1, 'actions': []},
            {'text': 'Acknowledged by @test_user_slack_alias', 'color': 'warning'},
        ])
