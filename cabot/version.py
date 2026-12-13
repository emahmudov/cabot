from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _distribution_version

try:
    version = _distribution_version('cabot')
except PackageNotFoundError:
    version = 'unknown'
