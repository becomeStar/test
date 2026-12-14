"""Preserve the 2022 SQLite search results, including its index-ID collisions.

Wagtail 2.16 matched IDs from the entire FTS index, then filtered the requested
queryset by those IDs. Thus an image match can also select a live page with the
same ID (e.g. Bagel for 'bread'). Modelsearch fixes that and changes ordering;
both changes are observable in the original public search and API output.
"""
from django.db.models import FloatField, OuterRef, Subquery
from modelsearch.backends.database.sqlite.query import MatchExpression, normalize
from modelsearch.backends.database.sqlite.sqlite import (
    SQLiteFTSIndexEntry, SQLiteSearchBackend, SQLiteSearchQueryCompiler,
)
from modelsearch.query import MatchAll, Not


class LegacySQLiteQueryCompiler(SQLiteSearchQueryCompiler):
    def search(self, config, start, stop, score_field=None):
        query = normalize(self.query)
        if isinstance(query, MatchAll):
            return self.queryset[start:stop]
        negated = isinstance(query, Not)
        if negated:
            query = query.subquery
            if isinstance(query, MatchAll):
                return self.queryset.none()
        expression = MatchExpression(
            self.fields or ['title', 'body'], self.build_search_query(query, config=config))
        matches = SQLiteFTSIndexEntry.objects.using(self.queryset.db).filter(expression)
        ids = matches.values_list('index_entry__object_id', flat=True)
        queryset = (self.queryset.exclude(pk__in=ids) if negated
                    else self.queryset.filter(pk__in=ids))
        if score_field is not None and not negated:
            rank = self._build_rank_expression(self.get_search_vectors(), config)
            scores = matches.annotate(score=rank).filter(
                index_entry__object_id=OuterRef('pk')).values('score')[:1]
            queryset = queryset.annotate(**{
                score_field: Subquery(scores, output_field=FloatField())})
        # 2.16 kept the caller's queryset ordering even for relevance searches.
        return queryset[start:stop]


class LegacySQLiteBackend(SQLiteSearchBackend):
    query_compiler_class = LegacySQLiteQueryCompiler
