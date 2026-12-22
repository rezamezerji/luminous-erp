from django import template

register = template.Library()


@register.filter
def sort_by_attribute(value, arg):
    return sorted(value, key=lambda x: getattr(x, arg), reverse=False)
