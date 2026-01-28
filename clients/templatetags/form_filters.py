from django import template

register = template.Library()


@register.filter
def add_class(value, arg):
    """
    Add CSS classes to form fields
    Usage in template: {{ field|add_class:"form-control" }}
    """
    if hasattr(value, 'field'):
        return value.as_widget(attrs={'class': arg})
    return value
