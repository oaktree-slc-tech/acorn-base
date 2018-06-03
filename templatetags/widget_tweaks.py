from .base import register


@register.filter
def add_widget_classes(widget, cstr):
	'''	Add the provided class string to the provided widget
	'''
	# Add provided string to existing class list
	if widget.field.widget.attrs.get('class'):
		widget.field.widget.attrs['class'] = ' '.join(widget.field.widget.attrs['class'], cstr)

	# No class list defined, create a new list
	else: widget.field.widget.attrs['class'] = cstr

	return widget