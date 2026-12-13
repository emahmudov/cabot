# cabot_alert_email

Email alerts for Cabot.

This plugin used to be installed from PyPI as `cabot-alert-email`. Its code was
brought into the Cabot repository from https://github.com/cabotapp/cabot-alert-email
(release 1.4.3, commit 7de057f) so that it can follow Cabot's Python and
Django upgrades. It keeps its module name, so existing
`CABOT_PLUGINS_ENABLED` settings, database tables and migrations stay
valid.

The upstream master branch has three later fixes that were never released
(duty officers are added to the recipients of critical alerts, recipients
are deduplicated, no email is sent without recipients). They change who
receives emails, so they are not included here yet.

Licensed under the MIT license, see [LICENSE](LICENSE).
