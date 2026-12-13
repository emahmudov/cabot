import os
from cabot.settings_utils import environ_get_list

broker_url = environ_get_list(['CELERY_BROKER_URL', 'CACHE_URL'])
# Set environment variable if you want to run tests without a redis instance

task_always_eager = environ_get_list(['CELERY_ALWAYS_EAGER', 'CELERY_TASK_ALWAYS_EAGER'], False)
backend = os.environ.get('CELERY_RESULT_BACKEND', None)
task_default_queue = os.environ.get('CELERY_DEFAULT_QUEUE', 'celery')

timezone = 'UTC'

# Keep retrying the broker connection at worker start-up, as Celery 5 did
# by default before this became a separate setting.
broker_connection_retry_on_startup = True
