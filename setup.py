#!/usr/bin/env python
import subprocess

from setuptools import find_packages, setup


def read_requirements(path):
    with open(path) as f:
        lines = (line.split('#', 1)[0].strip() for line in f)
        return [line for line in lines if line]


def git_version():
    """Version from `git describe`, made PEP 440 compliant.

    "0.11.16" stays as it is, "0.11.16-12-gabc1234" becomes
    "0.11.16.post12+gabc1234".
    """
    try:
        described = subprocess.check_output(
            ['git', 'describe', '--tags'], stderr=subprocess.DEVNULL
        ).decode().strip()
    except (OSError, subprocess.CalledProcessError):
        return '0.dev'
    tag, separator, rest = described.partition('-')
    if not separator:
        return tag
    distance, _, commit = rest.partition('-')
    return '%s.post%s+%s' % (tag, distance, commit)


setup(
    name='cabot',
    version=git_version(),
    description="Self-hosted, easily-deployable monitoring and alerts service"
                " - like a lightweight PagerDuty",
    long_description=open('README.md').read(),
    long_description_content_type='text/markdown',
    author="Arachnys",
    author_email='info@arachnys.com',
    url='http://cabotapp.com',
    license='MIT',
    install_requires=(read_requirements('requirements.txt') +
                      read_requirements('requirements-plugins.txt')),
    packages=find_packages(),
    include_package_data=True,
    entry_points={
        'console_scripts': [
            'cabot = cabot.entrypoint:main',
        ],
    },
    zip_safe=False
)
