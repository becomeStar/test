from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ('base', '0007_preserve_legacy_search_queries'),
        ('wagtailsearchpromotions', '0005_switch_query_model'),
    ]
    # Existing promotions must point at the copied queries before removal.
    run_before = [('wagtailsearch', '0008_remove_query_and_querydailyhits_models')]
    operations = []
