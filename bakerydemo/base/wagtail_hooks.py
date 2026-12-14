from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet, SnippetViewSetGroup

from bakerydemo.breads.models import Country, BreadIngredient, BreadType
from bakerydemo.base.models import People, FooterText


class BreadIngredientAdmin(SnippetViewSet):
    model = BreadIngredient
    search_fields = ('name',)


class BreadTypeAdmin(SnippetViewSet):
    model = BreadType
    search_fields = ('title',)


class BreadCountryAdmin(SnippetViewSet):
    model = Country
    search_fields = ('title',)


class BreadModelAdminGroup(SnippetViewSetGroup):
    menu_label = 'Bread Categories'
    menu_icon = 'folder-open-inverse'
    menu_order = 200
    items = (BreadIngredientAdmin, BreadTypeAdmin, BreadCountryAdmin)


class PeopleModelAdmin(SnippetViewSet):
    model = People
    menu_label = 'People'
    icon = 'group'
    list_display = ('first_name', 'last_name', 'job_title', 'thumb_image')
    list_filter = ('job_title',)
    search_fields = ('first_name', 'last_name', 'job_title')


class FooterTextAdmin(SnippetViewSet):
    model = FooterText
    search_fields = ('body',)


class BakeryModelAdminGroup(SnippetViewSetGroup):
    menu_label = 'Bakery Misc'
    menu_icon = 'folder-open-inverse'
    menu_order = 300
    items = (PeopleModelAdmin, FooterTextAdmin)


register_snippet(BreadModelAdminGroup)
register_snippet(BakeryModelAdminGroup)
