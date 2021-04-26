from six.moves import html_parser
from .base import register


@register.filter
def html_unescape(val, *args, **kwargs):
	'''	Return an unescaped HTML input string
	'''
	parser = html_parser.HTMLParser()
	return parser.unescape(val)


@register.filter
def remove_newlines(val, *args, **kwargs):
	'''	Remove all new lines in the provided string
	'''
	return val.replace('\n', '')


@register.filter
def double2single_quote(val, *args, **kwargs):
	'''	Replace all double quote characters in the provided string with single quotes
	'''
	return val.replace('"', "'")
