import os


def strtobool(val):
    """Convert a string representation of truth to 1 or 0.

    Same rules as the former distutils.util.strtobool, which was removed
    from the standard library in Python 3.12.
    """
    val = val.lower()
    if val in ('y', 'yes', 't', 'true', 'on', '1'):
        return 1
    if val in ('n', 'no', 'f', 'false', 'off', '0'):
        return 0
    raise ValueError('invalid truth value %r' % (val,))


def force_bool(val):
    return strtobool(str(val))


def environ_get_list(names, default=None):
    for name in names:
        if name in os.environ:
            return os.environ[name]
    return default
