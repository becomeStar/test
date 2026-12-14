"""Keep the pre-3.0 StreamField schema explicit in historical migrations.

The current StreamField is a JSONField. Replacing the old import with that
class would silently change migration state and hide the required ALTERs.
"""
import json

from django.db import models


class LegacyStreamField(models.TextField):
    def __init__(self, block_types=(), **kwargs):
        self.block_types = block_types
        super().__init__(**kwargs)

    def deconstruct(self):
        name, path, args, kwargs = super().deconstruct()
        return name, path, [self.block_types], kwargs


def normalize_stream_fields(apps, schema_editor):
    """Empty legacy TEXT is an empty stream; reject malformed JSON before ALTER."""
    alias = schema_editor.connection.alias
    for model in apps.get_models():
        fields = [field for field in model._meta.local_fields
                  if isinstance(field, LegacyStreamField)]
        for field in fields:
            for pk, value in model.objects.using(alias).values_list('pk', field.name).iterator():
                if value in ('', None):
                    model.objects.using(alias).filter(pk=pk).update(**{field.name: '[]'})
                elif not isinstance(json.loads(value), list):
                    raise ValueError('%s.%s (%s) is not a JSON stream' %
                                     (model._meta.label, field.name, pk))
