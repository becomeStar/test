"""Progressive enhancement for the editor toolbar on this same-origin site."""
import re

from django import template
from django.urls import reverse
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def local_admin_links(rendered_item):
    """Make framework-rendered admin links usable in the no-JavaScript fallback."""
    admin_path = re.escape(reverse('wagtailadmin_home'))
    html, count = re.subn(
        r'(href=")(?:https?:)?//[^"/]+(' + admin_path + r'[^\"]*)"',
        r'\1\2"', str(rendered_item))
    return mark_safe(html) if count else ''
