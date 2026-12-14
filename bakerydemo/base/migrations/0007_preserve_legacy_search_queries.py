from django.db import migrations


def copy_queries(apps, schema_editor):
    """Copy before Wagtail 6's removal and before promotions change their FK."""
    connection = schema_editor.connection
    alias = connection.alias
    if 'wagtailsearch_query' not in connection.introspection.table_names():
        return
    Query = apps.get_model('wagtailsearchpromotions', 'Query')
    DailyHits = apps.get_model('wagtailsearchpromotions', 'QueryDailyHits')
    with connection.cursor() as cursor:
        cursor.execute('SELECT id, query_string FROM wagtailsearch_query')
        for pk, query_string in cursor.fetchall():
            query, _ = Query.objects.using(alias).get_or_create(
                pk=pk, defaults={'query_string': query_string})
            if query.query_string != query_string:
                raise RuntimeError('Conflicting legacy search query ID: %s' % pk)
        cursor.execute('SELECT query_id, date, hits FROM wagtailsearch_querydailyhits')
        for query_id, date, hits in cursor.fetchall():
            DailyHits.objects.using(alias).get_or_create(
                query_id=query_id, date=date, defaults={'hits': hits})


class Migration(migrations.Migration):
    dependencies = [
        ('base', '0006_char_field_remove_null'),
        ('wagtailsearchpromotions', '0003_query_querydailyhits'),
    ]
    run_before = [
        ('wagtailsearch', '0008_remove_query_and_querydailyhits_models'),
        ('wagtailsearchpromotions', '0005_switch_query_model'),
    ]
    operations = [migrations.RunPython(copy_queries, migrations.RunPython.noop)]
