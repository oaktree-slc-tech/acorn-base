import re, types
from copy import copy
from django.template import Library, Node, TemplateSyntaxError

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


def silence_without_field(fn):
	def wrapped(field, attr):
		if not field:
			return ""
		return fn(field, attr)
	return wrapped


def _process_field_attributes(field, attr, process):

	# split attribute name and value from 'attr:value' string
	params = attr.split(':', 1)
	attribute = params[0]
	value = params[1] if len(params) == 2 else True

	field = copy(field)

	# decorate field.as_widget method with updated attributes
	old_as_widget = field.as_widget

	def as_widget(self, widget=None, attrs=None, only_initial=False):
		attrs = attrs or {}
		process(widget or self.field.widget, attrs, attribute, value)
		html = old_as_widget(widget, attrs, only_initial)
		self.as_widget = old_as_widget
		return html

	field.as_widget = types.MethodType(as_widget, field)
	return field


@register.filter("attr")
@silence_without_field
def set_attr(field, attr):

	def process(widget, attrs, attribute, value):
		attrs[attribute] = value

	return _process_field_attributes(field, attr, process)



ATTRIBUTE_RE = re.compile(r"""
	(?P<attr>
		[\w_-]+
	)
	(?P<sign>
		\+?=
	)
	(?P<value>
	['"]? # start quote
		[^"']*
	['"]? # end quote
	)
""", re.VERBOSE | re.UNICODE)


@register.tag
def render_field(parser, token):
	""" Render a form field using given attribute-value pairs
	Takes form field as first argument and list of attribute-value pairs for
	all other arguments.  Attribute-value pairs should be in the form of
	attribute=value or attribute="a value" for assignment and attribute+=value
	or attribute+="value" for appending.
	"""
	error_msg = '%r tag requires a form field followed by a list of attributes and values in the form attr="value"' % token.split_contents()[0]
	try:
		bits = token.split_contents()
		tag_name = bits[0]
		form_field = bits[1]
		attr_list = bits[2:]
	except ValueError:
		raise TemplateSyntaxError(error_msg)

	form_field = parser.compile_filter(form_field)

	set_attrs = []
	append_attrs = []
	for pair in attr_list:
		match = ATTRIBUTE_RE.match(pair)
		if not match:
			raise TemplateSyntaxError(error_msg + ": %s" % pair)
		dct = match.groupdict()
		attr, sign, value = \
			dct['attr'], dct['sign'], parser.compile_filter(dct['value'])
		if sign == "=":
			set_attrs.append((attr, value))
		else:
			append_attrs.append((attr, value))

	return FieldAttributeNode(form_field, set_attrs, append_attrs)


class FieldAttributeNode(Node):
	'''	Helper class which manages the rendering of widgets with customizations
	'''
	def __init__(self, field, set_attrs, append_attrs):
		self.field = field
		self.set_attrs = set_attrs
		self.append_attrs = append_attrs

	def render(self, context):
		bounded_field = self.field.resolve(context)
		field = getattr(bounded_field, 'field', None)
		if (
			getattr(bounded_field, 'errors', None) and
			'WIDGET_ERROR_CLASS' in context
		):
			bounded_field = append_attr(bounded_field, 'class:%s' %
										context['WIDGET_ERROR_CLASS'])
		if field and field.required and 'WIDGET_REQUIRED_CLASS' in context:
			bounded_field = append_attr(bounded_field, 'class:%s' %
										context['WIDGET_REQUIRED_CLASS'])
		for k, v in self.set_attrs:
			if k == 'type':
				bounded_field.field.widget.input_type = v.resolve(context)
			else:
				bounded_field = \
					set_attr(bounded_field, '%s:%s' % (k, v.resolve(context)))
		for k, v in self.append_attrs:
			bounded_field = \
				append_attr(bounded_field, '%s:%s' % (k, v.resolve(context)))

		return str(bounded_field)


