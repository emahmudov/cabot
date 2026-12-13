import json

from django import template
from django.core.serializers import serialize
from django.core.serializers.json import DjangoJSONEncoder
from django.db.models.query import QuerySet
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def jsonify(value):
    """Render a value as JSON for use inside a <script> block.

    Querysets use Django's serializer, anything else json.dumps with
    DjangoJSONEncoder, so dates and decimals work. This replaces the
    filter from the unmaintained django-jsonify package and keeps its
    output format.
    """
    if isinstance(value, QuerySet):
        return mark_safe(serialize('json', value))
    return mark_safe(json.dumps(value, cls=DjangoJSONEncoder))
