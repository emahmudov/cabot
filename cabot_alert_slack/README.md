# cabot_alert_slack

Slack alerts through an incoming webhook for Cabot.

This plugin used to be installed from PyPI as `cabot-alert-slack`. Its code was
brought into the Cabot repository from https://github.com/cabotapp/cabot-alert-slack
(release 0.8.3, commit a547ce4) so that it can follow Cabot's Python and
Django upgrades. It keeps its module name, so existing
`CABOT_PLUGINS_ENABLED` settings, database tables and migrations stay
valid.

Licensed under the MIT license, see [LICENSE](LICENSE).
